// Proper triangle crossings on a sequence of triangular surface meshes.
// The current-frame box test is conservative. Rest gaps never gate the dense count.
#include <algorithm>
#include <array>
#include <cmath>
#include <numeric>
#include <vector>

namespace {
struct V {
    double x, y, z;
    V operator-(V b) const { return {x - b.x, y - b.y, z - b.z}; }
};
V cross(V a, V b) {
    return {a.y*b.z - a.z*b.y, a.z*b.x - a.x*b.z, a.x*b.y - a.y*b.x};
}
double dot(V a,V b) {return a.x*b.x + a.y*b.y + a.z*b.z;}
struct Box {
    V lo, hi;
    void add(V p) {
        lo.x=std::min(lo.x,p.x); hi.x=std::max(hi.x,p.x);
        lo.y=std::min(lo.y,p.y); hi.y=std::max(hi.y,p.y);
        lo.z=std::min(lo.z,p.z); hi.z=std::max(hi.z,p.z);
    }
};
struct Tri {
    V p[3], e, g, normal;
    Box box;
    void update(const V* v,const int* f) {
        for (int j=0;j<3;j++) p[j]=v[f[j]];
        e=p[1]-p[0]; g=p[2]-p[0]; normal=cross(e,g);
        box={p[0],p[0]}; box.add(p[1]); box.add(p[2]);
    }
};
// A transversal edge must pierce the open triangle. Pure boundary contact and
// coplanar overlap are outside this diagnostic. Bit 1 reproduces the older
// tolerances for a matched-screen control. Bit 0 uses tighter tolerances.
int pierce(V p,V q,const Tri& t) {
    V d=q-p,h=cross(d,t.g);
    double det=dot(h,t.e);
    if (std::abs(det)<=1e-18) return 0;
    V s=p-t.p[0],x=cross(s,t.e);
    double inv=1.0/det, u=dot(s,h)*inv, v=dot(d,x)*inv, a=dot(t.g,x)*inv;
    double margin=std::min({u,v,1-u-v,a,1-a});
    return (margin>1e-9) | (2*(margin>1e-5 && std::abs(det)>1e-13));
}
bool one_side(const Tri& a,const Tri& b) {
    double x=dot(b.normal,a.p[0]-b.p[0]), y=dot(b.normal,a.p[1]-b.p[0]), z=dot(b.normal,a.p[2]-b.p[0]);
    return (x>0 && y>0 && z>0) || (x<0 && y<0 && z<0);
}
int hit(const Tri& a,const Tri& b) {
    if (one_side(a,b) || one_side(b,a)) return 0;
    int flags=0;
    for (int i=0;i<3 && flags!=3;i++) {
        flags|=pierce(a.p[i],a.p[(i+1)%3],b);
        flags|=pierce(b.p[i],b.p[(i+1)%3],a);
    }
    return flags;
}
bool old_gap(const Box&a,const Box&b) {
    return a.lo.x>b.hi.x+.003 || a.lo.y>b.hi.y+.003 || a.lo.z>b.hi.z+.003 ||
           b.lo.x>a.hi.x+.003 || b.lo.y>a.hi.y+.003 || b.lo.z>a.hi.z+.003;
}
}

// Frame 0 is the original mesh. Frame 1 is the settled reference.
// Output columns: crossing pairs, new pairs, old gap+tolerance pairs,
// old tolerance only, signed volume in cubic metres, degenerate faces.
extern "C" void screen_mesh(const double* input,int frames,int nv,const int* faces,int nf,double* output) {
    static_assert(sizeof(V)==3*sizeof(double));
    std::vector<Tri> triangles(nf);
    std::vector<int> order(nf);
    std::iota(order.begin(),order.end(),0);
    std::vector<unsigned char> flags(nf*nf);
    for(int n=0;n<frames;n++) {
        auto v=reinterpret_cast<const V*>(input+n*nv*3);
        auto out=output+6*n;
        std::fill_n(out,6,0.);
        for(int a=0;a<nf;a++) {
            auto &t=triangles[a];
            t.update(v,faces+3*a);
            out[4]+=dot(t.p[0]-v[0],t.normal)/6;
            out[5]+=(dot(t.normal,t.normal)<1e-24);
        }
        if(n==0) {
            for(int i=0;i<nf;i++) for(int j=i+1;j<nf;j++) {
                bool adjacent=false;
                for(int p=0;p<3;p++) for(int q=0;q<3;q++) adjacent|=faces[3*i+p]==faces[3*j+q];
                flags[i*nf+j]=adjacent?1:(old_gap(triangles[i].box,triangles[j].box)?2:0);
            }
        }
        // Insertion sort exploits temporal coherence, also safe after fast motion.
        for(int i=1;i<nf;i++) {
            int j=i,k=order[i];
            while(j>0 && triangles[order[j-1]].box.lo.x>triangles[k].box.lo.x) {
                order[j]=order[j-1]; --j;
            }
            order[j]=k;
        }
        for(int p=0;p<nf;p++) {
            int i=order[p];
            auto &a=triangles[i]; auto &A=a.box;
            for(int q=p+1;q<nf;q++) {
                int j=order[q];
                auto &b=triangles[j]; auto &B=b.box;
                if(B.lo.x>A.hi.x) break;
                if(B.lo.y>A.hi.y || A.lo.y>B.hi.y || B.lo.z>A.hi.z || A.lo.z>B.hi.z) continue;
                auto &state=flags[std::min(i,j)*nf+std::max(i,j)];
                if(state&1) continue;
                int h=hit(a,b);
                if(h&1) {
                    ++out[0];
                    if(n<2) state|=4;
                    else if(!(state&4)) ++out[1];
                }
                if(h&2) {
                    ++out[3];
                    if(state&2) ++out[2];
                }
            }
        }
    }
}
