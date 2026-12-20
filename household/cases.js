window.householdCases = [
  {
    "name": "Tools",
    "poster": "tools/paintbrush-603-6-1-close",
    "items": [
      {
        "id": "comb",
        "name": "Lift and return a comb",
        "question": "Can one step along the handle change the lift?",
        "text": "The nearest grasp slips at the base of the teeth. With the same DP3 proposal, the contact scores move the fingers onto the handle. The comb stays at least 43.2 mm above its starting height during the hold and lands 13.6 mm from the target.",
        "meta": "Simulation · Fixed DP3 proposal · Seed 101 · Pose 603 · 6 N",
        "source": "tools",
        "clips": [
          [
            "tools/paintbrush-603-6-2",
            "Nearest site",
            "Site 3 · slips"
          ],
          [
            "tools/paintbrush-603-6-1",
            "Field2Contact",
            "Site 2 · returned"
          ]
        ]
      },
      {
        "id": "pen",
        "name": "Return a light brush pen",
        "question": "Does the release test fit a light tool?",
        "text": "Both grasps lift the pen and return it within 1 mm. Both fail the historical support check. The 14 g pen weighs just 0.14 N, below the 0.20 N threshold. Both pass when support is measured relative to object weight.",
        "meta": "Simulation · Fixed DP3 proposal · Seed 303 · Pose 603 · 3 N",
        "source": "tools",
        "clips": [
          [
            "tools/brushpen-603-3-2",
            "Nearest site",
            "78.9 mm lift"
          ],
          [
            "tools/brushpen-603-3-1",
            "Field2Contact",
            "72.9 mm lift"
          ]
        ]
      },
      {
        "id": "eraser",
        "name": "Lift a whiteboard eraser",
        "question": "A high lift can hide the wrong contact",
        "text": "The eraser rises about 78 mm in both trials. Neither grip meets the handle criterion. The fingers also load the wiping pad, so a lift alone would overstate success.",
        "meta": "Simulation · Fixed ACT proposal · Seed 101 · Pose 603 · 3 N",
        "source": "tools",
        "clips": [
          [
            "tools/eraser-603-3-0",
            "Nearest site",
            "Site 1 · mixed load"
          ],
          [
            "tools/eraser-603-3-1",
            "Field2Contact",
            "Site 2 · mixed load"
          ]
        ]
      }
    ]
  },
  {
    "name": "Bags",
    "poster": "bags/cyform19b",
    "items": [
      {
        "id": "cyform",
        "name": "Bring the bag inside the target",
        "question": "Both grasps hold. Which one lands inside?",
        "text": "The fingers keep the same handle in both runs. Changing from site 2 to site 1 brings the bag inside the 25 mm target radius. Local shortening rises slightly, from 1.83% to 2.13%. The enhanced proposal already favors site 1 before final scoring.",
        "meta": "Simulation · CYFORM 19B · Seed 101 · Pose 842 · Left support · 3 N",
        "source": "bags",
        "clips": [
          [
            "bags/cyform19b-dp3",
            "DP3 and DP3 + Field2Contact",
            "44.22 → 22.91 mm error"
          ]
        ],
        "fixed": true
      },
      {
        "id": "sling",
        "name": "Hold gently, land off target",
        "question": "Does a gentler grip guarantee delivery?",
        "text": "Both grasps hold the sling. Moving from site 1 to site 5 cuts local shortening from 3.28% to 0.37%, but the bag lands outside the 25 mm target radius.",
        "meta": "Simulation · Stylized Sling · Seed 202 · Pose 841 · Right support · 3 N",
        "source": "bags",
        "clips": [
          [
            "bags/stylizedsling-dp3",
            "DP3 and DP3 + Field2Contact",
            "5.55 → 28.13 mm error"
          ]
        ],
        "fixed": true
      },
      {
        "id": "prada",
        "name": "Carry a small shoulder bag",
        "question": "How does the grip affect the landing?",
        "text": "The baseline gripper misses the handle at site 5. At site 1 the enhanced adapter establishes two-finger contact and delivers the bag with 6.74% shortening and 14.95 mm placement error.",
        "meta": "Simulation · Prada replica · Seed 303 · Pose 841 · Right support · 3 N",
        "source": "bags",
        "clips": [
          [
            "bags/pradareplica-act",
            "ACT and ACT + Field2Contact",
            "227.04 → 14.95 mm error"
          ]
        ],
        "fixed": true
      },
      {
        "id": "bag",
        "name": "Carry a shopping bag",
        "question": "Do both fingers catch the same handle?",
        "text": "DP3 delivers the bag with 3.95% local shortening and a 20.2 mm placement error. ACT misses the handle. Each unaugmented adapter picked the same site as its enhanced version in this trial.",
        "meta": "Simulation · ATOM Shopping Handbag · Seed 101 · Pose 842 · Left support · 3 N",
        "source": "trio",
        "clips": [
          [
            "trio/atomshopping-i14-site1-view",
            "DP3 + Field2Contact",
            "Site 1 · delivered"
          ],
          [
            "trio/atomshopping-i14-site3-view",
            "ACT + Field2Contact",
            "Site 3 · missed"
          ]
        ]
      },
      {
        "id": "purse",
        "name": "Reach into a bin",
        "question": "A target on the handle can still miss",
        "text": "Both requests lie on the designated handle. Neither approach establishes a two-finger grip. A missed grasp has no measured compression.",
        "meta": "Simulation · Gucci Purse · Seed 101 · Pose 842 · Left support · 3 N",
        "source": "trio",
        "clips": [
          [
            "trio/guccipurse-i10-site2-view",
            "DP3 + Field2Contact",
            "Site 2 · missed"
          ],
          [
            "trio/guccipurse-i10-site3-view",
            "ACT + Field2Contact",
            "Site 3 · missed"
          ]
        ]
      },
      {
        "id": "bag-bakedsatchel",
        "name": "Baked Satchel",
        "question": "Baked Satchel · Delivered",
        "text": "The gripper supports the handle through the transfer and releases the bag inside the 25 mm target radius. Peak local shortening is 0.65%.",
        "meta": "Simulation · P.Thomson · Seed 101 · Pose 841 · Support L · 3 N",
        "source": "bags",
        "clips": [
          [
            "bags/bakedsatchel",
            "DP3 + Field2Contact · Site 3",
            "23.9 mm placement error"
          ]
        ],
        "fixed": true
      },
      {
        "id": "bag-egobolsa",
        "name": "Ego Bolsa",
        "question": "Ego Bolsa · Delivered",
        "text": "The gripper supports the handle through the transfer and releases the bag inside the 25 mm target radius. Peak local shortening is 2.53%.",
        "meta": "Simulation · egoprint · Seed 101 · Pose 841 · Support L · 3 N",
        "source": "bags",
        "clips": [
          [
            "bags/egobolsa",
            "DP3 + Field2Contact · Site 1",
            "13.8 mm placement error"
          ]
        ],
        "fixed": true
      },
      {
        "id": "bag-eroltote",
        "name": "Erol Tote",
        "question": "Erol Tote · Delivered",
        "text": "The gripper supports the handle through the transfer and releases the bag inside the 25 mm target radius. Peak local shortening is 2.87%.",
        "meta": "Simulation · erol.parmaksiz · Seed 101 · Pose 842 · Support L · 3 N",
        "source": "bags",
        "clips": [
          [
            "bags/eroltote",
            "DP3 + Field2Contact · Site 1",
            "10.0 mm placement error"
          ]
        ],
        "fixed": true
      },
      {
        "id": "bag-stylizedsling",
        "name": "Stylized Sling",
        "question": "Stylized Sling · Delivered",
        "text": "The gripper supports the handle through the transfer and releases the bag inside the 25 mm target radius. Peak local shortening is 3.28%.",
        "meta": "Simulation · Hao Chun Chao · Seed 101 · Pose 841 · Support R · 3 N",
        "source": "bags",
        "clips": [
          [
            "bags/stylizedsling",
            "DP3 + Field2Contact · Site 1",
            "5.5 mm placement error"
          ]
        ],
        "fixed": true
      },
      {
        "id": "bag-whiteoff",
        "name": "White Off",
        "question": "White Off · Delivered",
        "text": "The gripper supports the handle through the transfer and releases the bag inside the 25 mm target radius. Peak local shortening is 12.91%.",
        "meta": "Simulation · Hyuu Mi · Seed 101 · Pose 841 · Support L · 3 N",
        "source": "bags",
        "clips": [
          [
            "bags/whiteoff",
            "DP3 + Field2Contact · Site 1",
            "10.6 mm placement error"
          ]
        ],
        "fixed": true
      },
      {
        "id": "bag-wrapspaper",
        "name": "Wraps Paper",
        "question": "Wraps Paper · Delivered",
        "text": "The gripper supports the handle through the transfer and releases the bag inside the 25 mm target radius. Peak local shortening is 2.93%.",
        "meta": "Simulation · nidhinobinu1 · Seed 101 · Pose 841 · Support L · 3 N",
        "source": "bags",
        "clips": [
          [
            "bags/wrapspaper",
            "DP3 + Field2Contact · Site 1",
            "7.5 mm placement error"
          ]
        ],
        "fixed": true
      },
      {
        "id": "bag-crowebag",
        "name": "Crowe Bag",
        "question": "Crowe Bag · Incomplete transfer",
        "text": "The fingers fail to secure the same handle. The transfer does not qualify as a delivery.",
        "meta": "Simulation · harrycrowe2001 · Seed 101 · Pose 841 · Support L · 3 N",
        "source": "bags",
        "clips": [
          [
            "bags/crowebag",
            "DP3 + Field2Contact · Site 3",
            "224.9 mm placement error"
          ]
        ],
        "fixed": true
      },
      {
        "id": "bag-cyform19b",
        "name": "CYFORM 19B",
        "question": "CYFORM 19B · Incomplete transfer",
        "text": "The approach reaches the handle but fails the sustained gentle hold test. Peak local shortening is 14.57%.",
        "meta": "Simulation · CYFORM · Seed 101 · Pose 841 · Support L · 3 N",
        "source": "bags",
        "clips": [
          [
            "bags/cyform19b",
            "DP3 + Field2Contact · Site 2",
            "61.2 mm placement error"
          ]
        ],
        "fixed": true
      },
      {
        "id": "bag-cyrilbag",
        "name": "Cyril Bag",
        "question": "Cyril Bag · Incomplete transfer",
        "text": "The handle stays in the gripper. The bag comes to rest outside the 25 mm placement tolerance. Peak local shortening is 1.15%.",
        "meta": "Simulation · Cyril43 · Seed 101 · Pose 841 · Support L · 3 N",
        "source": "bags",
        "clips": [
          [
            "bags/cyrilbag",
            "DP3 + Field2Contact · Site 1",
            "73.6 mm placement error"
          ]
        ],
        "fixed": true
      },
      {
        "id": "bag-emelybag",
        "name": "Emely Bag",
        "question": "Emely Bag · Incomplete transfer",
        "text": "The handle stays in the gripper. The bag comes to rest outside the 25 mm placement tolerance. Peak local shortening is 4.05%.",
        "meta": "Simulation · emelyarules · Seed 101 · Pose 841 · Support L · 3 N",
        "source": "bags",
        "clips": [
          [
            "bags/emelybag",
            "DP3 + Field2Contact · Site 2",
            "65.1 mm placement error"
          ]
        ],
        "fixed": true
      },
      {
        "id": "bag-irsleather",
        "name": "IRS Leather",
        "question": "IRS Leather · Incomplete transfer",
        "text": "The approach reaches the handle but fails the sustained gentle hold test.",
        "meta": "Simulation · irs1182 · Seed 101 · Pose 841 · Support L · 3 N",
        "source": "bags",
        "clips": [
          [
            "bags/irsleather",
            "DP3 + Field2Contact · Site 1",
            "42.0 mm placement error"
          ]
        ],
        "fixed": true
      },
      {
        "id": "bag-jodigift",
        "name": "Jodi Gift",
        "question": "Jodi Gift · Incomplete transfer",
        "text": "The approach reaches the handle but fails the sustained gentle hold test. Peak local shortening is 5.97%.",
        "meta": "Simulation · Artistjodi · Seed 101 · Pose 841 · Support L · 3 N",
        "source": "bags",
        "clips": [
          [
            "bags/jodigift",
            "DP3 + Field2Contact · Site 2",
            "244.4 mm placement error"
          ]
        ],
        "fixed": true
      },
      {
        "id": "bag-oldgripsack",
        "name": "Old Gripsack",
        "question": "Old Gripsack · Incomplete transfer",
        "text": "The fingers fail to secure the same handle. The transfer does not qualify as a delivery.",
        "meta": "Simulation · GbIKA4 · Seed 101 · Pose 842 · Support L · 3 N",
        "source": "bags",
        "clips": [
          [
            "bags/oldgripsack",
            "DP3 + Field2Contact · Site 2",
            "203.7 mm placement error"
          ]
        ],
        "fixed": true
      },
      {
        "id": "bag-palshop",
        "name": "Palshop",
        "question": "Palshop · Incomplete transfer",
        "text": "The approach reaches the handle but fails the sustained gentle hold test. Peak local shortening is 58.57%.",
        "meta": "Simulation · varun pal · Seed 101 · Pose 842 · Support R · 3 N",
        "source": "bags",
        "clips": [
          [
            "bags/palshop",
            "DP3 + Field2Contact · Site 1",
            "106.3 mm placement error"
          ]
        ],
        "fixed": true
      },
      {
        "id": "bag-pradareplica",
        "name": "Prada replica",
        "question": "Prada replica · Incomplete transfer",
        "text": "The handle stays in the gripper. The bag comes to rest outside the 25 mm placement tolerance. Peak local shortening is 5.04%.",
        "meta": "Simulation · Sadia M · Seed 101 · Pose 841 · Support L · 3 N",
        "source": "bags",
        "clips": [
          [
            "bags/pradareplica",
            "DP3 + Field2Contact · Site 1",
            "32.9 mm placement error"
          ]
        ],
        "fixed": true
      },
      {
        "id": "bag-renova",
        "name": "Renova",
        "question": "Renova · Incomplete transfer",
        "text": "The approach reaches the handle but fails the sustained gentle hold test. Peak local shortening is 12.41%.",
        "meta": "Simulation · Baha Sukkar · Seed 101 · Pose 841 · Support L · 3 N",
        "source": "bags",
        "clips": [
          [
            "bags/renova",
            "DP3 + Field2Contact · Site 1",
            "220.5 mm placement error"
          ]
        ],
        "fixed": true
      },
      {
        "id": "bag-tuili",
        "name": "Tuili",
        "question": "Tuili · Incomplete transfer",
        "text": "The fingers fail to secure the same handle. The transfer does not qualify as a delivery.",
        "meta": "Simulation · eeelabvisual · Seed 101 · Pose 841 · Support L · 3 N",
        "source": "bags",
        "clips": [
          [
            "bags/tuili",
            "DP3 + Field2Contact · Site 2",
            "14.8 mm placement error"
          ]
        ],
        "fixed": true
      },
      {
        "id": "bag-venturabag",
        "name": "Ventura Bag",
        "question": "Ventura Bag · Incomplete transfer",
        "text": "The fingers fail to secure the same handle. The transfer does not qualify as a delivery.",
        "meta": "Simulation · GianninaVentura · Seed 101 · Pose 841 · Support L · 3 N",
        "source": "bags",
        "clips": [
          [
            "bags/venturabag",
            "DP3 + Field2Contact · Site 3",
            "248.7 mm placement error"
          ]
        ],
        "fixed": true
      },
      {
        "id": "bag-woodensling",
        "name": "Wooden Sling",
        "question": "Wooden Sling · Incomplete transfer",
        "text": "The fingers fail to secure the same handle. The transfer does not qualify as a delivery.",
        "meta": "Simulation · eeelabvisual · Seed 101 · Pose 841 · Support L · 3 N",
        "source": "bags",
        "clips": [
          [
            "bags/woodensling",
            "DP3 + Field2Contact · Site 1",
            "32.7 mm placement error"
          ]
        ],
        "fixed": true
      }
    ]
  },
  {
    "name": "Bananas",
    "poster": "trio/banana4-close",
    "items": [
      {
        "id": "banana",
        "name": "Turn the stem or press the flesh",
        "question": "Where should the fingers touch the same banana?",
        "text": "The stem supports a turn. A gentle squeeze measures the flesh against a support. The two tasks use separate fits and fixtures. Both baseline and enhanced policies choose the same sites. The turn passes, but the subsequent return fails.",
        "meta": "Simulation · Squash 4 · DP3 + Field2Contact · Seed 101 · Pose 801 · 3 N",
        "source": "trio",
        "clips": [
          [
            "trio/banana4",
            "Turn · site 1",
            "30.59° rotation"
          ],
          [
            "trio/press-banana4-site3",
            "Press · site 3",
            "3.40% shortening"
          ]
        ]
      },
      {
        "id": "force",
        "name": "Change the grip force",
        "question": "A firm grasp can spoil the turn",
        "text": "At 3 N the grasp stays below the 15% shortening limit. At 6 N the stem compresses further, and the banana turns only 13.30° of the requested 30°.",
        "meta": "Simulation · Squash 4 · DP3 + Field2Contact · Seed 101 · Pose 801",
        "source": "trio",
        "clips": [
          [
            "trio/banana4",
            "3 N · site 1",
            "12.61% shortening"
          ],
          [
            "trio/banana4-6N",
            "6 N · site 1",
            "23.78% shortening"
          ]
        ]
      },
      {
        "id": "stem",
        "name": "Transfer a site across shapes",
        "question": "The same site index can land on different tissue",
        "text": "All adapters request the first site. One grip spans both stem and flesh. The other lands on the body and shortens the local span by 19.64%. Neither completes the stem turn.",
        "meta": "Simulation · DP3 + Field2Contact · Seed 101 · Pose 801 · 3 N",
        "source": "trio",
        "clips": [
          [
            "trio/banana2",
            "Squash 2",
            "Mixed contact"
          ],
          [
            "trio/banana5",
            "Squash 5",
            "Body contact"
          ]
        ]
      },
      {
        "id": "press",
        "name": "Probe the supported flesh",
        "question": "Can the robot measure deformation without rolling the fruit?",
        "text": "Both grips sustain pressure on the supported flesh. The first uses a new pose of the development scan. The second is a single transfer example on a different scan.",
        "meta": "Simulation · DP3 + Field2Contact · Seed 101 · 3 N",
        "source": "trio",
        "clips": [
          [
            "trio/press-banana1-site3",
            "Squash 1 · pose 77",
            "2.41% shortening"
          ],
          [
            "trio/press-banana4-site3",
            "Squash 4 · pose 801",
            "3.40% shortening"
          ]
        ]
      }
    ]
  },
  {
    "name": "Writing",
    "poster": "trio/brush5-site3-close",
    "items": [
      {
        "id": "brush",
        "name": "Trace a curve with brush 4",
        "question": "Can the tip stay on the page?",
        "text": "Both grasps keep the brush under load for more than 70 mm of continuous tracing. The ink follows the simulated tip contact. Try the next brush to see a stroke break early.",
        "meta": "Simulation · Brush 4 · Seed 101 · Pose 603 · 5 N",
        "source": "trio",
        "clips": [
          [
            "trio/brush4-site2",
            "ACT · site 2",
            "70.20 mm stroke"
          ],
          [
            "trio/brush4-site1",
            "ACT + Field2Contact",
            "72.30 mm stroke"
          ]
        ]
      },
      {
        "id": "marker3",
        "name": "Marker 3",
        "question": "Can a different grip keep the tip on track?",
        "text": "The baseline stroke breaks at 39.75 mm. Moving one site toward the back extends continuous contact to 71.55 mm. Both adapters gain one success in 24 decisions, on this same marker and start.",
        "meta": "Simulation · DP3 · seed 101 · pose 913 · 5 N",
        "source": "markers",
        "clips": [
          [
            "markers/marker3-913-site3",
            "DP3 · site 3",
            "39.75 mm · Fail"
          ],
          [
            "markers/marker3-913-site2",
            "DP3 + Field2Contact · 2",
            "71.55 mm · Pass"
          ]
        ]
      },
      {
        "id": "stroke",
        "name": "Lose contact with brush 5",
        "question": "A different grip breaks the stroke",
        "text": "ACT clears the 55 mm continuous tracing requirement. With Field2Contact the grip shifts to site 1 and the longest continuous stroke falls short. Across the pen tests, each enhanced adapter completes one fewer trial out of 18.",
        "meta": "Simulation · Brush 5 · Seed 101 · Pose 603 · 5 N",
        "source": "trio",
        "clips": [
          [
            "trio/brush5-site3",
            "ACT · site 3",
            "72.00 mm stroke"
          ],
          [
            "trio/brush5-site1",
            "ACT + Field2Contact",
            "29.85 mm stroke"
          ]
        ]
      },
      {
        "id": "nibs",
        "name": "Compare two flexible tips",
        "question": "Where does the trace stop?",
        "text": "The first tip loses continuous contact before 55 mm. On the second brush the same ACT adapter and controller sustain a longer stroke.",
        "meta": "Simulation · ACT + Field2Contact · Seed 101 · Pose 603 · 5 N",
        "source": "trio",
        "clips": [
          [
            "trio/brush3-site2",
            "Brush 3 · site 2",
            "36.60 mm stroke"
          ],
          [
            "trio/brush4-site1",
            "Brush 4 · site 1",
            "72.30 mm stroke"
          ]
        ]
      },
      {
        "id": "marker4",
        "name": "Broad-tip marker",
        "question": "Do both sites work?",
        "text": "Both grips complete the curve, with less than a millimeter between them.",
        "meta": "Simulation · ACT · seed 303 · pose 603 · 5 N",
        "source": "markers",
        "clips": [
          [
            "markers/marker4-603-site3",
            "ACT · site 3",
            "72.15 mm · Pass"
          ],
          [
            "markers/marker4-603-site1",
            "ACT + Field2Contact · 1",
            "72.60 mm · Pass"
          ]
        ]
      },
      {
        "id": "marker0",
        "name": "Marker 0",
        "question": "Can the grip rescue this pose?",
        "text": "All five sites fall short of 55 mm of continuous contact in this pose.",
        "meta": "Simulation · DP3 · seed 101 · pose 913 · 5 N",
        "source": "markers",
        "clips": [
          [
            "markers/marker0-913-site3",
            "DP3 · site 3",
            "45.15 mm · Fail"
          ],
          [
            "markers/marker0-913-site2",
            "DP3 + Field2Contact · 2",
            "29.40 mm · Fail"
          ]
        ]
      },
      {
        "id": "marker1",
        "name": "Marker 1",
        "question": "Is the longer stroke enough?",
        "text": "The new grip adds 5.25 mm, but the stroke still breaks before 55 mm.",
        "meta": "Simulation · ACT · seed 101 · pose 913 · 5 N",
        "source": "markers",
        "clips": [
          [
            "markers/marker1-913-site2",
            "ACT · site 2",
            "36.60 mm · Fail"
          ],
          [
            "markers/marker1-913-site3",
            "ACT + Field2Contact · 3",
            "41.85 mm · Fail"
          ]
        ]
      }
    ]
  },
  {
    "name": "Drawers",
    "poster": "drawer/drawer21-A-217-site3-close",
    "items": [
      {
        "id": "drawer",
        "name": "Open a drawer gently",
        "question": "Same opening, less indentation",
        "text": "Both pulls open the drawer by about 108 mm. Moving the fingers to the reinforced band reduces peak indentation. Across four simulated drawer shapes, both methods open every drawer.",
        "meta": "Simulation · Synthetic spring sleeve · Shape 21 · Seed 101 · Start 217 · 3 N",
        "source": "drawer",
        "clips": [
          [
            "drawer/drawer21-A-217-site3",
            "ACT · site 3",
            "1.612 mm indentation"
          ],
          [
            "drawer/drawer21-A-217-site1",
            "ACT + Field2Contact",
            "0.455 mm indentation"
          ]
        ]
      },
      {
        "id": "support",
        "name": "Swap the internal support",
        "question": "What happens when the stiff band moves?",
        "text": "The two sleeves look alike. We swap the internal spring stiffness and recalibrate. ACT with Field2Contact changes its grip to the other band while keeping peak indentation below 0.5 mm in both pulls.",
        "meta": "Simulation · ACT + Field2Contact · Shape 21 · Seed 101 · Start 217 · 3 N",
        "source": "drawer",
        "clips": [
          [
            "drawer/drawer21-A-217-site1",
            "Support A · site 1",
            "0.455 mm indentation"
          ],
          [
            "drawer/drawer21-B-217-site3",
            "Support B · site 3",
            "0.469 mm indentation"
          ]
        ]
      }
    ]
  },
  {
    "name": "Bottles",
    "poster": "bottles/w5-dp3",
    "items": [
      {
        "id": "w5",
        "name": "W5 bottle",
        "question": "W5 · Bottle transfer",
        "text": "Both grasps reach the target. Moving from site 5 to site 4 brings simulated shell closure below the 5% limit. Measured stiffness maps provide the calibration.",
        "meta": "Simulation · dm_control · Seed 303 · Pose 101 · 3 N",
        "source": "bottles",
        "clips": [
          [
            "bottles/w5-dp3",
            "DP3 and DP3 + Field2Contact",
            "5.26% → 4.32%"
          ]
        ],
        "fixed": true
      },
      {
        "id": "mustard",
        "name": "Mustard bottle",
        "question": "Mustard · Bottle transfer",
        "text": "On the mustard bottle the same change in site index pushes closure above 5%. The gain on W5 and this loss cancel out. Across the two bottles both DP3 variants pass 12 of 48 decisions.",
        "meta": "Simulation · dm_control · Seed 303 · Pose 101 · 3 N",
        "source": "bottles",
        "clips": [
          [
            "bottles/mustard-dp3",
            "DP3 and DP3 + Field2Contact",
            "3.31% → 5.50%"
          ]
        ],
        "fixed": true
      },
      {
        "id": "shampoo",
        "name": "Shampoo bottle",
        "question": "Shampoo · Training demonstration",
        "text": "A prescribed grip misses the target. The grip at site 5 supplied a successful demonstration. These are prescribed training actions.",
        "meta": "Simulation · dm_control · Development pose 11 · 6 N",
        "source": "bottles",
        "clips": [
          [
            "bottles/shampoo-dev",
            "Development actions",
            "Prescribed development grips"
          ]
        ],
        "fixed": true
      }
    ]
  },
  {
    "name": "Lids",
    "poster": "uncap/uncap-18-4-close",
    "items": [
      {
        "id": "cap",
        "name": "Turn a threaded lid",
        "question": "The wrist turns. Does the cap follow?",
        "text": "The lower grip turns the wrist without engaging the lid. The higher grip turns the lid and raises it 1.78 mm along the thread. This test uses new poses of one bottle.",
        "meta": "Simulation · Model 3822 · Seed 101 · Pose A · Partial turn",
        "source": "cap",
        "clips": [
          [
            "cap/cap-18-3",
            "DP3 · site 4",
            "0.02° reverse"
          ],
          [
            "cap/cap-18-4",
            "DP3 + Field2Contact",
            "70.28° turn"
          ]
        ]
      },
      {
        "id": "uncap",
        "name": "Twist and lift the lid",
        "question": "A loose lid can still slip",
        "text": "Both grips turn the lid far enough to unlock it. Only site 4 retains the cap during the lift. The higher grip loses it, leaving almost no clearance above the neck.",
        "meta": "Simulation · Model 3933 · Seed 101 · Pose A · Perturbation 101",
        "source": "uncap",
        "clips": [
          [
            "uncap/uncap-30-3",
            "DP3 · site 4",
            "66.24 mm clearance"
          ],
          [
            "uncap/uncap-30-4",
            "DP3 + Field2Contact",
            "Lost grip"
          ]
        ]
      },
      {
        "id": "caps-3517",
        "name": "Remove lids 3517 and 3558",
        "question": "Lift the cap clear of the neck",
        "text": "The gripper unscrews both lids, lifts them and maintains at least 30 mm of clearance. Each panel shows a different bottle geometry at the same start and perturbation.",
        "meta": "Simulation · DP3 + Field2Contact · Seed 101 · Pose A · Perturbation 101",
        "source": "uncap",
        "clips": [
          [
            "uncap/uncap-6-4",
            "Model 3517",
            "62.54 mm clearance"
          ],
          [
            "uncap/uncap-12-4",
            "Model 3558",
            "77.72 mm clearance"
          ]
        ]
      },
      {
        "id": "caps-3615",
        "name": "Remove lids 3615 and 3854",
        "question": "Lift the cap clear of the neck",
        "text": "The gripper unscrews both lids, lifts them and maintains at least 30 mm of clearance. Each panel shows a different bottle geometry at the same start and perturbation.",
        "meta": "Simulation · DP3 + Field2Contact · Seed 101 · Pose A · Perturbation 101",
        "source": "uncap",
        "clips": [
          [
            "uncap/uncap-18-4",
            "Model 3615",
            "70.55 mm clearance"
          ],
          [
            "uncap/uncap-24-4",
            "Model 3854",
            "75.98 mm clearance"
          ]
        ]
      },
      {
        "id": "thread",
        "name": "Change the thread conditions",
        "question": "A large rotation can hide a slipping grip",
        "text": "The cap turns by about 70° in both trials. When the approach is offset and grip friction is lower, two-finger contact falls below the required 70% of the turn.",
        "meta": "Simulation · DP3 + Field2Contact · Model 3822 · Seed 101 · Pose A",
        "source": "cap",
        "clips": [
          [
            "cap/cap-18-4",
            "Nominal · site 5",
            "100% bilateral contact"
          ],
          [
            "cap/cap-20-4",
            "Offset and low grip",
            "58.46% bilateral contact"
          ]
        ]
      },
      {
        "id": "tighten",
        "name": "Reverse the turn",
        "question": "One grasp for both directions",
        "text": "The same contact site turns the cap in either direction. The scripted wrist motion sets the direction. The contact adapter chooses the grip height.",
        "meta": "Simulation · DP3 + Field2Contact · Model 3822 · Seed 101 · Pose A",
        "source": "cap",
        "clips": [
          [
            "cap/cap-18-4",
            "Loosen",
            "70.28°"
          ],
          [
            "cap/cap-19-4",
            "Tighten",
            "74.75°"
          ]
        ]
      }
    ]
  },
  {
    "name": "Pumps",
    "poster": "pump/pump-9-3-close",
    "items": [
      {
        "id": "pump",
        "name": "Press a dispenser",
        "question": "Does the fingertip engage the pump?",
        "text": "With one fixed DP3 proposal, site 5 misses the moving head. At site 4 the finger overlaps its edge and completes the stroke. Peak contact reaches 34 N. This test measures actuation and release, with no force limit in the score.",
        "meta": "Simulation · Model 101566 · Seed 202 · Pose 42",
        "source": "pump",
        "clips": [
          [
            "pump/pump-9-4",
            "Nearest site",
            "0.00 mm travel"
          ],
          [
            "pump/pump-9-3",
            "Field2Contact",
            "4.03 mm travel"
          ]
        ]
      },
      {
        "id": "pumps",
        "name": "Compare different travel limits",
        "question": "How far should the plunger move?",
        "text": "The heads have 9.6 and 4.0 mm of travel. Both depress by more than 70% and return after release. Each panel uses a different dispenser and start.",
        "meta": "Simulation · DP3 + Field2Contact · Seeds 101 and 202 · Poses 17 and 42",
        "source": "pump",
        "clips": [
          [
            "pump/pump-5-2",
            "Model 101490",
            "9.09 mm travel"
          ],
          [
            "pump/pump-9-3",
            "Model 101566",
            "4.03 mm travel"
          ]
        ]
      }
    ]
  },
  {
    "name": "Wiping",
    "poster": "sponge/ycb-vertical-close",
    "items": [
      {
        "id": "sponge",
        "name": "Keep the sponge on the counter",
        "question": "How can a firm grip miss the wipe?",
        "text": "Both runs use the same contact site. With a tilted approach, the arm collides with the stool and the sponge loses counter contact. A vertical approach keeps it on the surface throughout the stroke. Only the controller changes.",
        "meta": "Simulation · YCB 026 · DP3 + Field2Contact · Seed 101 · Pose 603 · 3 N",
        "source": "sponge",
        "clips": [
          [
            "sponge/ycb-tilted",
            "Inclined approach",
            "−92.20 mm travel"
          ],
          [
            "sponge/ycb-vertical",
            "Vertical approach",
            "164.27 mm travel"
          ]
        ]
      },
      {
        "id": "wipe",
        "name": "Slide a second sponge",
        "question": "A gentler squeeze over the same distance",
        "text": "At site 2 the sponge travels 163.76 mm. At site 3 it travels 163.90 mm with less peak shortening. Both wipes maintain contact with the worktop.",
        "meta": "Simulation · PartInstruct sponge · Fixed DP3 proposal · Seed 101 · Pose 603 · 3 N",
        "source": "sponge",
        "clips": [
          [
            "sponge/partinstruct-nearest",
            "Nearest site",
            "2.31% shortening"
          ],
          [
            "sponge/partinstruct-full",
            "Field2Contact",
            "1.51% shortening"
          ]
        ]
      },
      {
        "id": "wipe-eraser",
        "name": "Slide a whiteboard eraser",
        "question": "A different grip on a flat eraser",
        "text": "The nearest grip slides the eraser 164.75 mm. The scored grip slides it 164.26 mm. Both pass the loaded sliding test. This example measures contact and travel only.",
        "meta": "Simulation · Fixed DP3 proposal · Seed 101 · Pose 603 · 3 N",
        "source": "sponge",
        "clips": [
          [
            "sponge/eraser-wipe-nearest",
            "Nearest site",
            "1.96% shortening"
          ],
          [
            "sponge/eraser-wipe-full",
            "Field2Contact",
            "1.78% shortening"
          ]
        ]
      }
    ]
  }
];
