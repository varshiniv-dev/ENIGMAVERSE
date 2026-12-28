"""Showcase Investigation Case — CASE #000: The Last Bell at Glasshouse Manor.

One extraordinarily detailed, logically consistent murder mystery package with
8 official printable/downloadable dossier documents, victim & suspect profiles,
chronological timeline, evidence locker, and server-side final accusation.
"""
from typing import Any, Dict, List, Optional, Tuple
from services.auth_service import log_activity

CASE_REF = "EV-CASE-000"
CASE_ACTION_SOLVED = "Solved Showcase Case #000: The Last Bell at Glasshouse Manor"
CULPRIT_ID = "marcus"

SHOWCASE_META: Dict[str, Any] = {
    "case_ref": CASE_REF,
    "title": "The Last Bell at Glasshouse Manor",
    "subtitle": "A Locked Conservatory Murder Investigation",
    "classification": "CONFIDENTIAL // BUREAU SPECIAL FILE",
    "incident_date": "14 November 2026",
    "location": "Glasshouse Manor — East Conservatory Archive",
    "summary": (
        "At 22:40 on 14 November 2026, Chief Curator Elena Voss (38) was found unresponsive "
        "inside the locked East Conservatory of Glasshouse Manor during an autumn rainstorm. "
        "The heavy bronze bell above the glass archway had fallen out of sequence, and a "
        "rare archival ledger was missing from the cedar cabinet. Three individuals remained "
        "on estate grounds between 21:45 and 22:40. Cross-examine every record, isolate the "
        "timeline contradiction, and name the killer."
    ),
    "victim": {
        "name": "Elena Voss",
        "age": 38,
        "role": "Chief Curator, Glasshouse Archive",
        "image": "images/victim-elena.jpg",
        "notes": "Discovered at 22:40 beside the shattered bell-pull tray. Time of death estimated 22:15–22:25.",
    },
    "suspects": [
        {
            "id": "marcus",
            "name": "Marcus Hale",
            "age": 45,
            "role": "Estate Architect & Restoration Lead",
            "image": None,
            "motive": "Elena threatened to publish audit findings showing Hale siphoned restoration funds using duplicate glasswork invoices.",
            "alibi": "Claims he signed out at the South Gate at 21:55 before the storm started and drove straight home.",
        },
        {
            "id": "nadia",
            "name": "Nadia Okafor",
            "age": 31,
            "role": "Investigative Archivist & Journalist",
            "image": None,
            "motive": "Had a heated disagreement with Elena over publishing unverified letters from the estate's founding collection.",
            "alibi": "Remained in the West Reading Room cataloguing film reels from 21:30 until the alarm bell sounded at 22:40.",
        },
        {
            "id": "arthur",
            "name": "Arthur Bell",
            "age": 62,
            "role": "Senior Groundskeeper",
            "image": None,
            "motive": "Served 29 years on the estate; received notice two weeks prior that his cottage lease would not be renewed.",
            "alibi": "Checking storm shutters in the North Greenhouse from 21:50 to 22:35; heard the conservatory bell strike once at 22:20.",
        },
    ],
    "timeline": [
        {"time": "21:30", "source": "West Wing Log", "event": "Nadia Okafor checks into the West Reading Room (camera-verified)."},
        {"time": "21:50", "source": "Witness Statement", "event": "Arthur Bell walks to North Greenhouse to latch storm shutters."},
        {"time": "21:55", "source": "Marcus Hale (Claim)", "event": "Hale claims he exited South Gate dry before rain began."},
        {"time": "22:05", "source": "Weather Station", "event": "Heavy rain begins across Glasshouse Manor grounds."},
        {"time": "22:14", "source": "Keycard Relay", "event": "Card #04 (Restoration Master — Marcus Hale) opens East Conservatory side door."},
        {"time": "22:18", "source": "EV-05 Pocket Watch", "event": "Elena's heirloom watch shatters on marble floor; hands frozen at 22:18."},
        {"time": "22:21", "source": "South Gate Sensor", "event": "Vehicle exit barrier lifts once for Hale's dark sedan — 26 minutes after his claim."},
        {"time": "22:40", "source": "Incident Report", "event": "Arthur Bell unlocks East Conservatory with master brass key and finds Elena."},
    ],
    "evidence": [
        {"id": "EV-01", "title": "East Conservatory Keycard Log", "type": "Digital Access", "summary": "Card #04 (assigned to Marcus Hale) unlocked the side vault at 22:14. No override code used."},
        {"id": "EV-02", "title": "West Wing CCTV Frame", "type": "Surveillance", "summary": "Nadia Okafor visibly seated at Reading Room desk continuously from 21:32 to 22:41."},
        {"id": "EV-03", "title": "Estate Weather Gauge", "type": "Environmental", "summary": "Zero precipitation until 22:05; torrential rainfall 22:05–22:55."},
        {"id": "EV-04", "title": "South Gate Barrier Telemetry", "type": "Access Control", "summary": "No outbound exit recorded between 21:40 and 22:20. One sedan exit logged at 22:21."},
        {"id": "EV-05", "title": "Cracked Heirloom Watch", "type": "Physical", "summary": "Stopped at 22:18 beside the fallen cedar ledger tray."},
        {"id": "EV-06", "title": "Wet Peat Soil Sample", "type": "Forensic Trace", "summary": "Fresh wet conservatory peat lifted from the south gate gravel tire track — impossible before 22:05 rain."},
    ],
}

SHOWCASE_DOCUMENTS: List[Dict[str, Any]] = [
    {
        "id": "incident-report",
        "code": "DOC-01",
        "ref": "INC-2026-0419",
        "title": "Official Police Incident Report",
        "category": "LAW ENFORCEMENT RECORD",
        "date": "14 NOV 2026 · 23:12 UTC",
        "stamp": "EVIDENCE COPY",
        "locked": False,
        "pages": "Page 1 of 1",
        "signoff": "Insp. M. Hargrave · Badge #4092",
        "annotation": "Verify South Gate camera sync before filing final indictment.",
        "sections": [
            ("Dispatch Summary", "Officers responded at 22:48 UTC to Glasshouse Manor following a 999 call from Senior Groundskeeper Arthur Bell. Victim Elena Voss (38) was pronounced deceased at the East Conservatory at 23:02 UTC."),
            ("Scene Condition", "Main double doors were locked from the interior. Side service door latched shut. Cedar archival cabinet forced open; Ledger Vol. IV absent. One brass desk lamp remained illuminated."),
            ("Immediate Actions", "Estate perimeter sealed at 23:05 UTC. Keycard relay dumped (EV-01), weather telemetry preserved (EV-03), South Gate barrier log archived (EV-04), and personal statements scheduled."),
        ],
    },
    {
        "id": "case-briefing",
        "code": "DOC-02",
        "ref": "BRF-2026-000",
        "title": "Case Briefing & Investigation Directive",
        "category": "BUREAU COMMAND BRIEF",
        "date": "15 NOV 2026 · 07:30 UTC",
        "stamp": "CONFIDENTIAL",
        "locked": False,
        "pages": "Page 1 of 1",
        "signoff": "Director Nyx · ENIGMAVERSE HQ",
        "annotation": "Three suspects, one broken alibi. Follow the rain timestamp.",
        "sections": [
            ("Assignment", "Cross-check all three suspect statements against automated estate logs. Do not rely on verbal departures; verify every exit against EV-04 and EV-03."),
            ("Core Questions", "1. Who possessed active access to the East Conservatory side door at 22:14? 2. Whose exit time conflicts with automated barrier telemetry? 3. Why was Ledger Vol. IV targeted?"),
            ("Financial Redaction", "Preliminary audit flagged duplicate invoices totalling [REDACTED — £184,000] routed through Hale Restoration Ltd. Original receipts retained inside Ledger Vol. IV."),
        ],
    },
    {
        "id": "victim-profile",
        "code": "DOC-03",
        "ref": "VIC-2026-EV01",
        "title": "Victim Profile — Elena Voss",
        "category": "PERSONNEL DOSSIER",
        "date": "15 NOV 2026 · 08:15 UTC",
        "stamp": "ARCHIVED",
        "locked": False,
        "pages": "Page 1 of 1",
        "signoff": "The Archivist · Records Division",
        "annotation": "Scheduled to deliver the audit dossier to trustees at 09:00 on 15 Nov.",
        "sections": [
            ("Biographical Record", "Elena Voss, age 38. Appointed Chief Curator of Glasshouse Archive in 2021. Known for rigorous provenance verification and zero-tolerance financial oversight."),
            ("Final Correspondence", "Draft email saved at 21:18 UTC addressed to Estate Trustees: 'Attached tomorrow morning: Ledger Vol. IV reconciliation showing unauthorized restoration billing.'"),
            ("Personal Effects", "Cracked gold pocket watch (EV-05, stopped at 22:18), conservatory brass key (on chain), and damp burgundy wool coat draped over chair."),
        ],
    },
    {
        "id": "suspect-dossiers",
        "code": "DOC-04",
        "ref": "SUS-2026-003",
        "title": "Suspect Dossiers (3 Subjects)",
        "category": "INVESTIGATIVE PROFILES",
        "date": "15 NOV 2026 · 09:00 UTC",
        "stamp": "RESTRICTED",
        "locked": False,
        "pages": "Page 1 of 1",
        "signoff": "Agent Raven · Field Forensics",
        "annotation": "Compare Marcus Hale's card assignment (#04) against EV-01.",
        "sections": [
            ("Subject A — Marcus Hale (45)", "Role: Estate Architect & Restoration Lead. Assigned Keycard #04 (all-hours side vault). Motive: Imminent exposure of inflated restoration billing. Claimed exit: 21:55."),
            ("Subject B — Nadia Okafor (31)", "Role: Investigative Archivist & Journalist. Motive: Editorial dispute over unverified founding letters. Verified presence: West Reading Room CCTV (EV-02, 21:32–22:41)."),
            ("Subject C — Arthur Bell (62)", "Role: Senior Groundskeeper. Motive: Pending cottage lease expiry. Location: North Greenhouse storm shutters (21:50–22:35). Reported hearing bell at 22:20."),
        ],
    },
    {
        "id": "witness-statement",
        "code": "DOC-05",
        "ref": "WIT-2026-AB09",
        "title": "Witness Statement — Arthur Bell",
        "category": "SWORN STATEMENT",
        "date": "15 NOV 2026 · 00:18 UTC",
        "stamp": "SWORN COPY",
        "locked": False,
        "pages": "Page 1 of 1",
        "signoff": "Arthur Bell (Witness) · Recorded by PC L. Grant",
        "annotation": "Rain started 'sharp past ten' — matches EV-03 exactly.",
        "sections": [
            ("Statement Text", "\"I went to bolt the North Greenhouse shutters at ten to ten. The rain broke hard just past ten — proper sheets of it. Around twenty past, maybe 22:20, I heard the East Conservatory bell strike once, dull and heavy. When I walked over with my brass key at twenty to eleven, the floor was wet by the side mat and Miss Voss was down.\""),
            ("Vehicle Observation", "\"I saw tail-lights pulling out past the South Gate shortly after the bell — definitely after the rain started, because the gravel was shining black under the lamps.\""),
        ],
    },
    {
        "id": "interrogation-transcript",
        "code": "DOC-06",
        "ref": "INT-2026-MH14",
        "title": "Interrogation Transcript — Marcus Hale",
        "category": "INTERVIEW RECORD",
        "date": "15 NOV 2026 · 10:42 UTC",
        "stamp": "CONFIDENTIAL",
        "locked": False,
        "pages": "Page 1 of 1",
        "signoff": "Insp. M. Hargrave · Audio Ref #TR-882",
        "annotation": "DIRECT CONTRADICTION: 'Left at 21:55 dry' vs. EV-04 exit at 22:21!",
        "sections": [
            ("Q: State your departure time on 14 November.", "HALE: \"I finished checking the east glazing joints and drove straight out the South Gate at 21:55. The roads were completely dry. I didn't see a drop of rain until I reached the bypass.\""),
            ("Q: Did anyone else hold Restoration Keycard #04?", "HALE: \"No. It's been in my coat pocket all week. If the log says 22:14, your computer clock is broken.\""),
            ("Q: Do you dispute Ledger Vol. IV contained billing records?", "HALE: \"[LONG PAUSE — 11 SECONDS] I'm not answering further questions about accounting without my solicitor.\""),
        ],
    },
    {
        "id": "forensic-report",
        "code": "DOC-07",
        "ref": "LAB-2026-088",
        "title": "Forensic Evidence Report",
        "category": "LABORATORY ANALYSIS",
        "date": "15 NOV 2026 · 13:20 UTC",
        "stamp": "CERTIFIED LAB",
        "locked": False,
        "pages": "Page 1 of 1",
        "signoff": "Dr. S. Patel · Chief Forensic Analyst",
        "annotation": "EV-01 clock verified accurate to ±1.2 seconds (NTP synced).",
        "sections": [
            ("Time-Sync Audit (EV-01 / EV-04)", "Both the East Conservatory keycard reader and South Gate exit barrier synchronize hourly via local NTP server. Drift measured at < 1.2 seconds. Keycard #04 entry (22:14) and sedan exit (22:21) are verified authentic."),
            ("Soil Trace (EV-06)", "Wet peat collected beside the South Gate barrier tire impression matches the mineral blend exclusive to the East Conservatory planter beds. Moisture saturation confirms contact after 22:05 rainfall onset."),
            ("Watch Analysis (EV-05)", "Impact fracture arrested balance wheel cleanly at 22:18:04 UTC — four minutes after Card #04 entry and three minutes before South Gate exit."),
        ],
    },
    {
        "id": "final-report",
        "code": "DOC-08",
        "ref": "CLS-2026-000",
        "title": "Final Investigation Report & Verdict",
        "category": "CLOSED CASE RECORD",
        "date": "15 NOV 2026 · 16:00 UTC",
        "stamp": "CASE CLOSED",
        "locked": True,
        "pages": "Page 1 of 1",
        "signoff": "Director Nyx · ENIGMAVERSE HQ",
        "annotation": "Arrest warrant executed for Marcus Hale — Ledger Vol. IV recovered.",
        "sections": [
            ("Verified Culprit", "MARCUS HALE (Estate Architect & Restoration Lead)."),
            ("Reconstructed Sequence", "Hale entered via Card #04 at 22:14 to remove Ledger Vol. IV before the morning trustee audit. Confronted by Elena Voss at 22:18 (EV-05 watch shattered), he fled the estate at 22:21 (EV-04), tracking rain-soaked conservatory peat onto the South Gate gravel (EV-06)."),
            ("Disposition", "Nadia Okafor cleared by continuous West Wing CCTV (EV-02). Arthur Bell cleared as reporting witness. Ledger Vol. IV recovered from Hale's studio boot."),
        ],
    },
]


def is_showcase_solved(db, user_id: int) -> bool:
    row = db.execute(
        "SELECT 1 FROM activity_logs WHERE user_id = ? AND action = ? LIMIT 1",
        (user_id, CASE_ACTION_SOLVED),
    ).fetchone()
    return row is not None


def get_showcase_data(db, user_id: int) -> Dict[str, Any]:
    solved = is_showcase_solved(db, user_id)
    docs = []
    for d in SHOWCASE_DOCUMENTS:
        is_locked = bool(d["locked"]) and not solved
        docs.append({
            **d,
            "is_locked": is_locked,
            "sections": [] if is_locked else d["sections"],
        })
    return {
        "meta": SHOWCASE_META,
        "documents": docs,
        "solved": solved,
    }


def get_showcase_document(db, user_id: int, doc_id: str) -> Optional[Dict[str, Any]]:
    solved = is_showcase_solved(db, user_id)
    doc = next((d for d in SHOWCASE_DOCUMENTS if d["id"] == doc_id), None)
    if not doc:
        return None
    if doc["locked"] and not solved:
        return {**doc, "is_locked": True, "sections": []}
    return {**doc, "is_locked": False}


def submit_showcase_accusation(db, user_id: int, suspect_id: str, evidence_ids: List[str]) -> Tuple[bool, Dict[str, Any]]:
    valid_ids = {s["id"] for s in SHOWCASE_META["suspects"]}
    if suspect_id not in valid_ids:
        return False, {"error": "Select a valid suspect from the dossier."}

    if suspect_id != CULPRIT_ID:
        return True, {
            "correct": False,
            "message": (
                "The forensic timeline contradicts that accusation. Cross-check Keycard #04 (EV-01), "
                "the rain onset (EV-03), and the South Gate exit log (EV-04)."
            ),
        }

    if not is_showcase_solved(db, user_id):
        log_activity(db, user_id, CASE_ACTION_SOLVED)
        db.commit()

    return True, {
        "correct": True,
        "message": (
            "CASE CLOSED. Marcus Hale's 21:55 dry-exit alibi is shattered by Keycard #04 (22:14), "
            "the pocket watch (22:18), the South Gate barrier (22:21), and wet conservatory peat (EV-06). "
            "DOC-08: Final Investigation Report is now unlocked!"
        ),
        "unlocked_doc": "final-report",
    }
