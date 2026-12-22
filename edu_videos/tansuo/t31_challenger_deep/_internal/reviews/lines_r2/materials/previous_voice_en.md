# Previous issues for voice_en only

[
  {
    "id": "I28",
    "key": "e3c80abef945",
    "item": "voice_en",
    "where": "l12",
    "dim": "V1, V4",
    "level_zh": "建议",
    "level": "minor",
    "law": "lines",
    "category": "英文口播",
    "dimension": "V1, V4",
    "shots": [
      "l12"
    ],
    "evidence": [
      "“The air in here stays at about surface pressure, so we don't feel that change. The hull withstands the high pressure outside. At the bottom, it'll be over a thousand times atmospheric pressure at the surface.”"
    ],
    "sources": [
      "a 位"
    ],
    "fix": "“The air in here stays at about the same pressure as the air at the surface, so we don't feel the change. The hull holds back the water pressure outside. At the bottom, that pressure will be more than a thousand times as high as the air pressure at the surface.”",
    "cost": "便宜",
    "src": "a",
    "orig": "“The air in here stays at about surface pressure, so we don't feel that change. The hull withstands the high pressure outside. At the bottom, it'll be over a thousand times atmospheric pressure at the surface.”",
    "problem": "A bit off in the final comparison: “over a thousand times atmospheric pressure at the surface” is correct-sounding technical prose but unnecessarily cumbersome to hear. The introductory “surface pressure” is clearer if explicitly tied to air, and “it” can be replaced with the quantity being compared.",
    "suggest": "“The air in here stays at about the same pressure as the air at the surface, so we don't feel the change. The hull holds back the water pressure outside. At the bottom, that pressure will be more than a thousand times as high as the air pressure at the surface.”",
    "judge_note": "",
    "status": "wontfix",
    "solution": "Retain or defer with the stated stage boundary.",
    "reason": "Retained the necessary distinction between external water pressure, cabin air pressure and surface atmospheric pressure; no unsupported rephrasing to gravity.",
    "files": [],
    "history": [
      {
        "at": "2026-12-06T22:14:36",
        "status": "open",
        "solution": ""
      }
    ]
  },
  {
    "id": "I29",
    "key": "37b8f449b8fe",
    "item": "voice_en",
    "where": "l15",
    "dim": "V1, V4, V5",
    "level_zh": "建议",
    "level": "minor",
    "law": "lines",
    "category": "英文口播",
    "dimension": "V1, V4, V5",
    "shots": [
      "l15"
    ],
    "evidence": [
      "“Yes, the window has to withstand it too. It's small and thick, and it's part of the pressure-resistant structure around us.”"
    ],
    "sources": [
      "a 位"
    ],
    "fix": "“Yes. That's why it's small and thick. Like the rest of the hull, it has to hold back the water pressure.”",
    "cost": "便宜",
    "src": "a",
    "orig": "“Yes, the window has to withstand it too. It's small and thick, and it's part of the pressure-resistant structure around us.”",
    "problem": "A bit off: “withstand” is already in Kai's question, and “part of the pressure-resistant structure around us” is a heavy noun phrase for a little window the characters are looking at. Keep the physical explanation and use the familiar word “hull,” introduced in l12.",
    "suggest": "“Yes. That's why it's small and thick. Like the rest of the hull, it has to hold back the water pressure.”",
    "judge_note": "",
    "status": "implemented",
    "solution": "Dialogue revision2 and concise diagram v3; shorter bilingual labels, matching depth figures, clear transitions; pending independent round2 verification.",
    "reason": "",
    "files": [
      "edu_videos\\tansuo\\t31_challenger_deep\\_internal\\production281\\build_episode.py",
      "edu_videos\\tansuo\\t31_challenger_deep\\_internal\\production281\\build_science_stills.py",
      "edu_videos\\tansuo\\t31_challenger_deep\\script.en.md",
      "edu_videos\\tansuo\\t31_challenger_deep\\script.md"
    ],
    "history": [
      {
        "at": "2026-12-06T22:14:35",
        "status": "open",
        "solution": ""
      }
    ]
  },
  {
    "id": "I30",
    "key": "4f6911c2b17f",
    "item": "voice_en",
    "where": "l18 — chapter link into the snailfish example",
    "dim": "V1, V2",
    "level_zh": "必改",
    "level": "critical",
    "law": "lines",
    "category": "英文口播",
    "dimension": "V1, V2",
    "shots": [
      "l18 — chapter link into the snailfish example"
    ],
    "evidence": [
      "“Let me bring up a reconstruction from records of other dives. This is another part of the Mariana Trench, where researchers filmed snailfish at around eight thousand meters.”"
    ],
    "sources": [
      "a 位"
    ],
    "fix": "“Let's see what researchers found on other dives. This reconstruction shows another part of the Mariana Trench, where they filmed snailfish about eight thousand meters down.”",
    "cost": "便宜",
    "src": "a",
    "orig": "“Let me bring up a reconstruction from records of other dives. This is another part of the Mariana Trench, where researchers filmed snailfish at around eight thousand meters.”",
    "problem": "Clearly off in its first sentence: “bring up a reconstruction from records” makes the listener process how the teaching asset was assembled before reaching the fish. It is sayable English, but the noun stack sounds like production documentation. As a linking line, even this degree of stiffness is a must-fix. Preserve the fact that this is a reconstruction, not the current live dive.",
    "suggest": "“Let's see what researchers found on other dives. This reconstruction shows another part of the Mariana Trench, where they filmed snailfish about eight thousand meters down.”",
    "judge_note": "",
    "status": "implemented",
    "solution": "Dialogue revision2 and concise diagram v3; shorter bilingual labels, matching depth figures, clear transitions; pending independent round2 verification.",
    "reason": "",
    "files": [
      "edu_videos\\tansuo\\t31_challenger_deep\\_internal\\production281\\build_episode.py",
      "edu_videos\\tansuo\\t31_challenger_deep\\_internal\\production281\\build_science_stills.py",
      "edu_videos\\tansuo\\t31_challenger_deep\\script.en.md",
      "edu_videos\\tansuo\\t31_challenger_deep\\script.md"
    ],
    "history": [
      {
        "at": "2026-12-06T22:14:35",
        "status": "open",
        "solution": ""
      }
    ]
  },
  {
    "id": "I31",
    "key": "a05a1c2ca0fc",
    "item": "voice_en",
    "where": "l27",
    "dim": "V1, V3, V5",
    "level_zh": "建议",
    "level": "minor",
    "law": "lines",
    "category": "英文口播",
    "dimension": "V1, V3, V5",
    "shots": [
      "l27"
    ],
    "evidence": [
      "“That's an amphipod, a small crustacean. Shrimp and crabs belong to that broader group too. Researchers have found some just a few centimeters long at nearly this depth.”"
    ],
    "sources": [
      "a 位"
    ],
    "fix": "“That's an amphipod. It's a small crustacean, so it's related to shrimp and crabs. Researchers have found amphipods just a few centimeters long almost this far down.”",
    "cost": "便宜",
    "src": "a",
    "orig": "“That's an amphipod, a small crustacean. Shrimp and crabs belong to that broader group too. Researchers have found some just a few centimeters long at nearly this depth.”",
    "problem": "A bit off: “belong to that broader group” sounds like a taxonomy lesson pasted into the encounter. After amphipod, crustacean, shrimp, and crabs, “some” also asks the listener to recover which animals were measured. Name amphipods again and make the relationship conversational.",
    "suggest": "“That's an amphipod. It's a small crustacean, so it's related to shrimp and crabs. Researchers have found amphipods just a few centimeters long almost this far down.”",
    "judge_note": "",
    "status": "implemented",
    "solution": "Dialogue revision2 and concise diagram v3; shorter bilingual labels, matching depth figures, clear transitions; pending independent round2 verification.",
    "reason": "",
    "files": [
      "edu_videos\\tansuo\\t31_challenger_deep\\_internal\\production281\\build_episode.py",
      "edu_videos\\tansuo\\t31_challenger_deep\\_internal\\production281\\build_science_stills.py",
      "edu_videos\\tansuo\\t31_challenger_deep\\script.en.md",
      "edu_videos\\tansuo\\t31_challenger_deep\\script.md"
    ],
    "history": [
      {
        "at": "2026-12-06T22:14:35",
        "status": "open",
        "solution": ""
      }
    ]
  },
  {
    "id": "I32",
    "key": "7eab243ed621",
    "item": "voice_en",
    "where": "l31",
    "dim": "V1, V3",
    "level_zh": "建议",
    "level": "minor",
    "law": "lines",
    "category": "英文口播",
    "dimension": "V1, V3",
    "shots": [
      "l31"
    ],
    "evidence": [
      "“Yes. These amphipods can feed on remains that reach the seafloor. Marine snow can bring them food, though some gets eaten or breaks down on the way. Food can come down the seafloor slopes to them too.”"
    ],
    "sources": [
      "a 位"
    ],
    "fix": "“Yes. They eat remains that reach the bottom. Some arrives as marine snow, although some of that gets eaten or breaks down before it gets here. More food can slide down the slopes into the trench.”",
    "cost": "便宜",
    "src": "a",
    "orig": "“Yes. These amphipods can feed on remains that reach the seafloor. Marine snow can bring them food, though some gets eaten or breaks down on the way. Food can come down the seafloor slopes to them too.”",
    "problem": "A bit off, chiefly in the last sentence: “come down the seafloor slopes to them too” stacks route, destination, and addition at the end. The repeated “can” and “food” give the whole answer a report-like rhythm. Keep both routes and the loss of food during descent.",
    "suggest": "“Yes. They eat remains that reach the bottom. Some arrives as marine snow, although some of that gets eaten or breaks down before it gets here. More food can slide down the slopes into the trench.”",
    "judge_note": "",
    "status": "implemented",
    "solution": "Dialogue revision2 and concise diagram v3; shorter bilingual labels, matching depth figures, clear transitions; pending independent round2 verification.",
    "reason": "",
    "files": [
      "edu_videos\\tansuo\\t31_challenger_deep\\_internal\\production281\\build_episode.py",
      "edu_videos\\tansuo\\t31_challenger_deep\\_internal\\production281\\build_science_stills.py",
      "edu_videos\\tansuo\\t31_challenger_deep\\script.en.md",
      "edu_videos\\tansuo\\t31_challenger_deep\\script.md"
    ],
    "history": [
      {
        "at": "2026-12-06T22:14:35",
        "status": "open",
        "solution": ""
      }
    ]
  },
  {
    "id": "I33",
    "key": "ed0bd7e62082",
    "item": "voice_en",
    "where": "l33 — chapter link into the return",
    "dim": "V2, V4",
    "level_zh": "必改",
    "level": "critical",
    "law": "lines",
    "category": "英文口播",
    "dimension": "V2, V4",
    "shots": [
      "l33 — chapter link into the return"
    ],
    "evidence": [
      "“The Pacific Plate bends downward here and moves beneath another plate. That downward bend creates the deep trench in the seafloor. It's time for us to head back.”"
    ],
    "sources": [
      "a 位"
    ],
    "fix": "“The Pacific Plate bends down here and moves beneath another plate. That bend forms the trench. Now that we've reached the bottom and had a look around, let's head back up.”",
    "cost": "便宜",
    "src": "a",
    "orig": "“The Pacific Plate bends downward here and moves beneath another plate. That downward bend creates the deep trench in the seafloor. It's time for us to head back.”",
    "problem": "A bit off as a complete turn: the geology answer is intelligible, but “It's time for us to head back” arrives as an unrelated schedule instruction immediately after it. The repeated “downward bend” also makes the explanation feel written. The strict chapter-transition rule applies.",
    "suggest": "“The Pacific Plate bends down here and moves beneath another plate. That bend forms the trench. Now that we've reached the bottom and had a look around, let's head back up.”",
    "judge_note": "",
    "status": "implemented",
    "solution": "Dialogue revision2 and concise diagram v3; shorter bilingual labels, matching depth figures, clear transitions; pending independent round2 verification.",
    "reason": "",
    "files": [
      "edu_videos\\tansuo\\t31_challenger_deep\\_internal\\production281\\build_episode.py",
      "edu_videos\\tansuo\\t31_challenger_deep\\_internal\\production281\\build_science_stills.py",
      "edu_videos\\tansuo\\t31_challenger_deep\\script.en.md",
      "edu_videos\\tansuo\\t31_challenger_deep\\script.md"
    ],
    "history": [
      {
        "at": "2026-12-06T22:14:35",
        "status": "open",
        "solution": ""
      }
    ]
  }
]
