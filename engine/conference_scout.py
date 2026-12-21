import json
import os
from datetime import datetime, timedelta, timezone

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATA_DIR = os.path.join(BASE_DIR, "data")
DASHBOARD_DIR = os.path.join(BASE_DIR, "dashboard")
CONFERENCES_JSON = os.path.join(DATA_DIR, "conferences.json")

# Drop any conference that has expired or closes within the next 24 hours
MIN_HOURS_REMAINING = 24

# Curated, officially verified, 100% FREE-TO-APPLY ($0 application fee) fully sponsored
# conferences, symposiums, and summits accepting applications as of Dec 21, 2026+.
# Zero pay-to-play youth forum mills ($10-$25 non-refundable lottery fee events rejected).
# Region values: "abroad" (flights + hotel + official visa support), "india" (travel + stay in India)
# Field values: "ai_tech", "business_startup", "leadership_global"
CURATED_CONFERENCES = [
    {
        "id": "pycon_de_2027",
        "title": "PyCon DE & PyData 2027 (Financial Aid Grant)",
        "organizer": "PyCon DE & PyData (Pioneers Hub)",
        "location": "Heidelberg, Germany",
        "country": "Germany",
        "region": "abroad",
        "field": "ai_tech",
        "event_dates": "Apr 20 - 22, 2027",
        "deadline_iso": "2026-12-27T22:59:00Z",
        "deadline_display": "Dec 28, 2026 (04:29 AM IST / Dec 27 23:59 CET)",
        "application_fee": "Free ($0)",
        "funding_badge": "Up to EUR 650 Flights + Pre-Booked Hotel + Free Pass + Visa Docs",
        "funding_breakdown": {
            "flights": "Up to EUR 650 intercontinental flight reimbursement",
            "stay": "Pre-booked shared hotel near venue (or up to EUR 150 lodging reimbursement)",
            "visa": "Official visa invitation letter + pre-booked hotel confirmation for German Schengen visa (visa fee not reimbursed)",
            "pass_extras": "Free 3-day in-person conference pass (EUR 790+ value); reimbursement paid post-attendance"
        },
        "funding_chips": ["Flights (EUR 650)", "Pre-Booked Hotel", "Visa Invite Letter", "Free EUR 790 Pass", "$0 App Fee"],
        "fit_score": 90,
        "eligibility": "Open globally to students, job seekers & builders needing financial aid (100% free to apply; no coding exam required).",
        "brief": "Europe's leading conference for applied AI and open source (2,000+ attendees, 150+ sessions), including dedicated tracks on AI value beyond coding, leadership, and applied AI products.",
        "strategy": "Emphasize your IIM Bangalore BBA DBE student status, Baidu Global AI Hackathon 2nd-place win, and hands-on AI workflow building. Request the pre-booked hotel option so you receive confirmed lodging paperwork for your Schengen visa immediately after the Jan 20 award notification.",
        "url": "https://pycon.de/financial-aid/",
        "tags": ["Applied AI", "Germany", "Schengen Visa Docs", "Student Priority"]
    },
    {
        "id": "nalanda_youth_seminar_2027",
        "title": "2nd International Youth Seminar (Nalanda University x Govt. of India)",
        "organizer": "Nalanda University & Ministry of Youth Affairs and Sports, Govt. of India",
        "location": "Nalanda University, Rajgir, Bihar, India",
        "country": "India",
        "region": "india",
        "field": "leadership_global",
        "event_dates": "Feb 25 - 27, 2027",
        "deadline_iso": "2026-12-31T18:29:00Z",
        "deadline_display": "Dec 31, 2026 (11:59 PM IST)",
        "application_fee": "Free (INR 0)",
        "funding_badge": "Domestic Travel + Campus/Hotel Stay + Full Seminar Access (Govt. of India)",
        "funding_breakdown": {
            "flights": "Travel expenses supported by Nalanda University for selected paper presenters",
            "stay": "Full accommodation and meals covered on-site at Nalanda University, Rajgir",
            "visa": "No visa required (Hosted in India)",
            "pass_extras": "Nil participation fee; official Ministry of Youth Affairs & Sports + Nalanda University recognition"
        },
        "funding_chips": ["Travel Funded", "Stay Covered", "India (No Visa)", "Govt. of India Backed", "INR 0 Fee"],
        "fit_score": 92,
        "eligibility": "Indian and international youth, undergrad scholars & practitioners under age 35. Requires a 2,000 to 2,500 word extended abstract.",
        "brief": "Second edition of the Government of India x Nalanda University International Seminar on 'India on the World Stage: Soft Power, Policy and Youth Diplomacy', covering policy innovation, digital soft power, and global leadership.",
        "strategy": "Write your 2,000-word extended abstract on India's AI & Digital Public Infrastructure (UPI/ONDC/AI startups) as global soft power. Official direct form link: https://forms.gle/BK3VtVLTDGmAmd2n8 (listed on the Ministry of External Affairs notice page).",
        "url": "https://www.hciwellington.gov.in/section/news/call-for-papers-2nd-international-youth-seminar-at-nalanda-university/",
        "tags": ["India", "Govt of India", "Travel + Stay", "Policy & Soft Power"]
    },
    {
        "id": "cmx_responsible_tech_ai_2027",
        "title": "Changemakers for Responsible Tech & AI 2027 (Asia Pacific Summit)",
        "organizer": "ChangemakerXchange (Supported by SAP & EY)",
        "location": "Asia Pacific Host City (4 Nights / 3 Days + SAP AI Hub)",
        "country": "Asia Pacific",
        "region": "abroad",
        "field": "ai_tech",
        "event_dates": "May - Jul 2027 (In-Person Summit)",
        "deadline_iso": "2027-01-06T23:59:00Z",
        "deadline_display": "Jan 7, 2027 (05:29 AM IST / Jan 6 UTC)",
        "application_fee": "Free ($0)",
        "funding_badge": "100% Fully Funded Flights + Hotel + Meals + EUR 1,200 Stipend + SAP/EY Access",
        "funding_breakdown": {
            "flights": "100% round-trip airfare booked and paid directly by ChangemakerXchange",
            "stay": "4 nights hotel accommodation, all catering/meals, and local transport fully covered",
            "visa": "Official visa invitation letter + confirmed hotel booking supplied (applicant handles embassy filing)",
            "pass_extras": "EUR 1,200 personal capacity-building stipend + SAP & EY executive mentorship + lifelong global alumni network"
        },
        "funding_chips": ["Flights Booked", "Hotel + Meals", "EUR 1,200 Stipend", "Visa Invite Letter", "$0 App Fee"],
        "fit_score": 98,
        "eligibility": "Ages 18 to 35; India explicitly eligible under Asia Pacific cohort. Founder, co-founder, or decision-making lead in an AI/tech initiative or pilot with clear social/user impact.",
        "brief": "Flagship SAP and EY-backed regional summit selecting 15 emerging Responsible Tech & AI builders across Asia Pacific for a fully funded 4-night summit, SAP regional AI hub presentation, and EUR 1,200 grant.",
        "strategy": "Highest-value AI + Entrepreneurship fit on the entire radar. Position your AI product builds (SlotSaver / consumer AI automations) around practical, accessible AI for everyday users and MSMEs in India rather than pure profit. Shortlisted candidates do a 30-min online interview in Jan/Feb.",
        "url": "https://changemakerxchange.org/ai/",
        "tags": ["SAP & EY Backed", "Responsible AI", "EUR 1,200 Grant", "India Eligible"]
    },
    {
        "id": "yenching_global_symposium_2027",
        "title": "Yenching Global Symposium (YGS) 2027",
        "organizer": "Yenching Academy of Peking University",
        "location": "Peking University, Beijing, China",
        "country": "China",
        "region": "abroad",
        "field": "leadership_global",
        "event_dates": "Apr 15 - 18, 2027",
        "deadline_iso": "2027-01-11T15:59:00Z",
        "deadline_display": "Jan 11, 2027 (09:29 PM IST; Early Bird Dec 28)",
        "application_fee": "Free ($0)",
        "funding_badge": "100% Fully Funded Flights + Beijing Lodging + Meals + Local Transit",
        "funding_breakdown": {
            "flights": "Round-trip airfare covered directly by Peking University / YGS organizers",
            "stay": "Accommodation, all meals, and local public transport in Beijing fully covered",
            "visa": "Official Peking University invitation letter provided (note: China visa fee is paid by the delegate)",
            "pass_extras": "Full 4-day symposium pass, negotiation workshops, cultural site visits, and global scholar network"
        },
        "funding_chips": ["Flights Paid", "Hotel + Meals", "PKU Visa Letter", "100% Free Apply", "Prestige Brand"],
        "fit_score": 91,
        "eligibility": "Born after May 1996, English proficient, and in FINAL YEAR of undergraduate studies (or Bachelor's holder) in any discipline. Note: verify you are in your final year before applying.",
        "brief": "Peking University's flagship international symposium bringing ~100 global delegates and 100 Yenching Scholars together in Beijing across business, innovation, tech going global, culture, and policy.",
        "strategy": "Highlight your India-China/global tech perspective (especially your Baidu Global AI Hackathon 2nd-place win, which directly connects to Chinese tech going global!). Keep every essay strictly under 200 words and record a crisp 60-second video in your own voice (YGS strictly checks against AI-written essays).",
        "url": "https://www.yenchingglobalsymposium.com/apply27",
        "tags": ["Peking University", "China", "Business & Global", "Final-Year UG+"]
    },
    {
        "id": "hansen_leadership_institute_2027",
        "title": "Hansen Leadership Institute 2027 (University of San Diego)",
        "organizer": "Fred J. Hansen Foundation & University of San Diego",
        "location": "San Diego, California, USA",
        "country": "USA",
        "region": "abroad",
        "field": "leadership_global",
        "event_dates": "Jun 29 - Jul 20, 2027",
        "deadline_iso": "2027-01-16T07:55:00Z",
        "deadline_display": "Jan 16, 2027 (01:25 PM IST / Jan 15 11:55 PM PT)",
        "application_fee": "Free ($0)",
        "funding_badge": "100% All-Expenses Paid USA Trip + DS-2019 Visa Sponsorship + Paid SEVIS Fee",
        "funding_breakdown": {
            "flights": "100% international round-trip airfare to San Diego paid directly by Fred J. Hansen Foundation",
            "stay": "3 weeks of room, board, meals, and all programmatic costs in California fully covered",
            "visa": "FULL US J-1 VISA SPONSORSHIP: Official University of San Diego DS-2019 form + PAID SEVIS fee + financial support letter",
            "pass_extras": "Only personal expense is passport + spending money; zero tuition or application fee"
        },
        "funding_chips": ["Flights Booked", "3-Wk Stay + Meals", "DS-2019 + SEVIS Paid", "USA California", "$0 App Fee"],
        "fit_score": 95,
        "eligibility": "Ages 20 to 25 on July 1, 2027, and completed at least 1 year of university (undergraduates eligible). Verify your age on July 1, 2027 before applying.",
        "brief": "Prestigious 3-week residential leadership, public speaking, mediation, and international cooperation institute hosted at the University of San Diego with global fellows from 20+ countries.",
        "strategy": "Best visa-sponsorship package available anywhere (they literally issue the J-1 DS-2019 and pay your SEVIS fee). Ask your academic referee early because references are ALSO due by Jan 15, 2027 PT and automatically verify your English proficiency.",
        "url": "https://hansenleadershipinstitute.org/apply-now/",
        "tags": ["USA Full Visa", "SEVIS Paid", "3-Week Institute", "Ages 20-25"]
    },
    {
        "id": "x402_payload_na_2027",
        "title": "x402 {payload} North America 2027 (AI Agent Commerce Summit)",
        "organizer": "The Linux Foundation",
        "location": "San Francisco, California, USA",
        "country": "USA",
        "region": "abroad",
        "field": "business_startup",
        "event_dates": "Feb 8 - 9, 2027",
        "deadline_iso": "2027-01-16T07:59:00Z",
        "deadline_display": "Jan 16, 2027 (01:29 PM IST / Jan 15 11:59 PM PST)",
        "application_fee": "Free ($0)",
        "funding_badge": "LF Travel Fund: Flights + SF Hotel + Airport Transfers + Free Pass + Visa Letter",
        "funding_breakdown": {
            "flights": "Coach round-trip airfare reimbursed via Linux Foundation Travel Fund",
            "stay": "Hotel accommodation for event dates + 1 night prior + airport transfers reimbursed",
            "visa": "Official Linux Foundation US visa invitation letter (3-day turnaround; embassy visa fee not reimbursed)",
            "pass_extras": "Pair with Registration Scholarship (closes Jan 27) for a complimentary pass. Note: tight US B1/B2 visa timeline if you do not already hold a US visa."
        },
        "funding_chips": ["Flights Reimbursed", "SF Hotel Covered", "US Visa Letter", "AI Agent Commerce", "$0 App Fee"],
        "fit_score": 93,
        "eligibility": "Open globally to students, founders, and community members without company travel sponsorship. Best if you already hold a valid US visa (short gap before Feb 8 event).",
        "brief": "Inaugural San Francisco summit uniting entrepreneurs, business leaders, and AI innovators around x402 internet-native payments and autonomous AI agent commerce.",
        "strategy": "Huge alignment with your business + AI agent profile (explicitly welcomes entrepreneurs and business leaders exploring agentic commerce models). Apply for the Travel Fund first via LFX Dashboard before Jan 15 PST.",
        "url": "https://events.linuxfoundation.org/x402-payload-north-america/attend/scholarships-travel-funding/",
        "tags": ["AI Commerce", "San Francisco", "Business + AI", "Linux Foundation"]
    },
    {
        "id": "kubecon_europe_agentics_2027",
        "title": "KubeCon + CloudNativeCon Europe 2027 (incl. Agentics Day: MCP + Agents)",
        "organizer": "Cloud Native Computing Foundation (CNCF / Linux Foundation)",
        "location": "Barcelona, Spain",
        "country": "Spain",
        "region": "abroad",
        "field": "ai_tech",
        "event_dates": "Mar 15 - 18, 2027",
        "deadline_iso": "2027-01-18T22:59:00Z",
        "deadline_display": "Jan 19, 2027 (04:29 AM IST / Jan 18 23:59 CET)",
        "application_fee": "Free ($0)",
        "funding_badge": "CNCF Travel Fund: Round-Trip Flights + Barcelona Hotel + Transfers + Visa Letter",
        "funding_breakdown": {
            "flights": "Economy round-trip airfare reimbursed via CNCF Travel Fund after attendance",
            "stay": "Barcelona hotel for event dates + 1 night prior + airport ground transport covered",
            "visa": "Official CNCF Schengen visa invitation letter (3-day processing; visa fee not covered)",
            "pass_extras": "Dan Kohn Registration Scholarship (closes Feb 5) provides complimentary conference pass. Co-located with Agentics Day: MCP + Agents and Cloud Native AI Day."
        },
        "funding_chips": ["Flights Reimbursed", "Barcelona Hotel", "Schengen Visa Letter", "MCP + Agents Track", "$0 App Fee"],
        "fit_score": 91,
        "eligibility": "Open globally to students, community builders, and underrepresented/self-funded applicants without company sponsorship.",
        "brief": "13,000+ attendees and 3,600+ tech companies in Barcelona, featuring dedicated co-located summits including Agentics Day (MCP + Agents), Cloud Native AI + Inference Day, and Open Sovereign AI Day.",
        "strategy": "Angle your application around your open-source/AI agent community builds and student status at IIM Bangalore (no employer sponsorship). Submit the Travel Fund before Jan 18 CET; decisions arrive Feb 1, giving ~6 weeks for Spain Schengen visa filing.",
        "url": "https://events.linuxfoundation.org/kubecon-cloudnativecon-europe/attend/scholarships-travel-funding/",
        "tags": ["Barcelona", "AI Agents & MCP", "13K Attendees", "CNCF Travel Fund"]
    },
    {
        "id": "lf_member_summit_2027",
        "title": "The Linux Foundation Member Summit 2027 (Business & Tech Strategy)",
        "organizer": "The Linux Foundation",
        "location": "Half Moon Bay, California, USA",
        "country": "USA",
        "region": "abroad",
        "field": "business_startup",
        "event_dates": "Feb 22 - 23, 2027",
        "deadline_iso": "2027-01-19T07:59:00Z",
        "deadline_display": "Jan 19, 2027 (01:29 PM IST / Jan 18 11:59 PM PST)",
        "application_fee": "Free ($0)",
        "funding_badge": "LF Travel Fund: Flights + California Hotel + Airport Transfers + Visa Letter",
        "funding_breakdown": {
            "flights": "Coach round-trip airfare reimbursed via Linux Foundation Travel Fund",
            "stay": "Hotel accommodation for event dates + 1 night prior + airport transfers covered",
            "visa": "Official Linux Foundation US visa invitation letter (reimbursement post-attendance; visa fee not covered)",
            "pass_extras": "Executive networking with business & tech leaders on digital transformation, open strategy, and partnerships"
        },
        "funding_chips": ["Flights Reimbursed", "California Hotel", "US Visa Letter", "Business Strategy", "$0 App Fee"],
        "fit_score": 87,
        "eligibility": "Open to active open-source/tech community contributors and emerging business leaders without corporate travel backing. Note: short US visa window before Feb 22 if you lack a US visa.",
        "brief": "Annual gathering in Half Moon Bay, California focused specifically on business leaders and tech strategists managing digital transformation, partnerships, and open-tech investments.",
        "strategy": "Non-coding executive strategy audience matches your BizOps/Product/IIM Bangalore background well. Note: LF typically funds at most one event per person per year, so prioritize AGNTCon SF or KubeCon Barcelona if you prefer a longer visa lead time.",
        "url": "https://events.linuxfoundation.org/lf-member-summit/attend/travel-funding/",
        "tags": ["California", "Business & Strategy", "Executive Network", "Linux Foundation"]
    },
    {
        "id": "opensearchcon_europe_2027",
        "title": "OpenSearchCon Europe 2027 (AI Search, RAG & Agentic Workflows)",
        "organizer": "OpenSearch Software Foundation (Linux Foundation)",
        "location": "Berlin, Germany",
        "country": "Germany",
        "region": "abroad",
        "field": "ai_tech",
        "event_dates": "Apr 7 - 8, 2027",
        "deadline_iso": "2027-02-14T22:59:00Z",
        "deadline_display": "Feb 15, 2027 (04:29 AM IST / Feb 14 23:59 CET)",
        "application_fee": "Free ($0)",
        "funding_badge": "LF Travel Fund: Flights + Berlin Hotel + Airport Transfers + Visa Letter",
        "funding_breakdown": {
            "flights": "Coach round-trip airfare reimbursed after attendance",
            "stay": "Berlin hotel for event dates + 1 night prior + airport transfers covered",
            "visa": "Official Schengen visa invitation letter from Linux Foundation (visa fee not covered)",
            "pass_extras": "Two full days of AI search, RAG, and agentic workflow sessions and hands-on workshops in Berlin"
        },
        "funding_chips": ["Flights Reimbursed", "Berlin Hotel", "Schengen Visa Letter", "RAG & AI Agents", "$0 App Fee"],
        "fit_score": 88,
        "eligibility": "Open globally to self-funded students, builders, and community members. Decisions announced Feb 26 (~6 weeks before Apr 7 event for German visa).",
        "brief": "Berlin conference focused on vector/hybrid AI search, RAG pipelines, agentic workflows, and data/AI product strategy for CTOs, product builders, and AI practitioners.",
        "strategy": "Great lower-competition European alternative to KubeCon. Mention your AI workflow and hackathon projects using search/retrieval agents and ask for reasonable economy travel costs.",
        "url": "https://events.linuxfoundation.org/opensearchcon-europe/attend/travel-funding/",
        "tags": ["Berlin", "RAG & Agentic AI", "Schengen Visa", "Linux Foundation"]
    },
    {
        "id": "pycon_us_2027",
        "title": "PyCon US 2027 Travel Grants (incl. Startup Row & AI Ecosystem)",
        "organizer": "Python Software Foundation (PSF)",
        "location": "Long Beach, California, USA",
        "country": "USA",
        "region": "abroad",
        "field": "ai_tech",
        "event_dates": "May 12 - 16, 2027",
        "deadline_iso": "2027-02-20T04:59:59Z",
        "deadline_display": "Feb 20, 2027 (10:29 AM IST / Feb 19 23:59 ET)",
        "application_fee": "Free ($0)",
        "funding_badge": "Up to $2,000 USD Flights + Hotel + Free Pass + Visa Letter + Denial Refund Shield",
        "funding_breakdown": {
            "flights": "Up to $2,000 USD international grant covering round-trip economy airfare to LAX/Long Beach",
            "stay": "Hotel/Airbnb lodging near Long Beach Convention Center (up to $350/night) included in grant",
            "visa": "Official PSF US Visitor Visa Letter + unique Visa Denial Refund Policy covering non-refundable ticket/airfare/hotel fees",
            "pass_extras": "Complimentary conference registration + access to Startup Row, student tracks, and AI community booths"
        },
        "funding_chips": ["Up to $2,000 Grant", "Flights + Hotel", "PSF Visa Letter", "Visa Denial Shield", "$0 App Fee"],
        "fit_score": 93,
        "eligibility": "Open globally to students, builders, speakers, and community members needing financial aid. Awarded Feb 26 (2.5 months before May 12 for US visa).",
        "brief": "World's largest Python and AI builder conference in California, featuring Startup Row, AI/automation product showcases, community booths, and student outreach.",
        "strategy": "PyCon US explicitly funds international students and community builders (not just hardcore core devs) and offers one of the most international-friendly visa protection policies in tech. Keep your requested budget realistic (~$1,600 to $1,900) and highlight your AI tools/hackathons.",
        "url": "https://us.pycon.org/2027/attend/travel-grants/",
        "tags": ["California", "Up to $2K Grant", "Startup Row", "Visa Protection"]
    },
    {
        "id": "pytorch_conf_europe_2027",
        "title": "PyTorch Conference Europe 2027 (Open Intelligence & Agentic AI)",
        "organizer": "PyTorch Foundation (Linux Foundation)",
        "location": "Amsterdam, Netherlands",
        "country": "Netherlands",
        "region": "abroad",
        "field": "ai_tech",
        "event_dates": "Apr 8 - 9, 2027",
        "deadline_iso": "2027-03-04T22:59:00Z",
        "deadline_display": "Mar 5, 2027 (04:29 AM IST / Mar 4 23:59 CET)",
        "application_fee": "Free ($0)",
        "funding_badge": "LF Travel Fund: Flights + Amsterdam Hotel + Transfers + Free Pass + Visa Letter",
        "funding_breakdown": {
            "flights": "Coach round-trip airfare reimbursed via Linux Foundation Travel Fund",
            "stay": "Amsterdam hotel accommodation (event dates + 1 night prior) + airport transfers covered",
            "visa": "Official Schengen visa invitation letter via PyTorch Foundation (visa fee not covered)",
            "pass_extras": "Pair with Registration Scholarship (closes Mar 17) for free conference pass covering LLMs, open models, and agentic AI"
        },
        "funding_chips": ["Flights Reimbursed", "Amsterdam Hotel", "Schengen Visa Letter", "Agentic AI + LLMs", "$0 App Fee"],
        "fit_score": 90,
        "eligibility": "Open globally to students, open-source AI builders, and underrepresented applicants without company sponsorship.",
        "brief": "Flagship European AI summit in Amsterdam gathering top AI pioneers, startups, and builders across LLMs, open models, agentic AI, and responsible AI.",
        "strategy": "Apply before Mar 4 CET (notifications Mar 11). If applying for both KubeCon Barcelona and PyTorch Amsterdam, note that LF rarely awards two travel grants to the same person in one year, so pick your top priority.",
        "url": "https://events.linuxfoundation.org/pytorch-conference-europe/attend/scholarships-travel-funding/",
        "tags": ["Amsterdam", "Open AI & LLMs", "Schengen Visa", "PyTorch Foundation"]
    },
    {
        "id": "agntcon_mcpcon_na_2027",
        "title": "AGNTCon + MCPCon North America 2027 (The AI Agents Conference)",
        "organizer": "Agentic AI Foundation (Linux Foundation)",
        "location": "Moscone Center, San Francisco, California, USA",
        "country": "USA",
        "region": "abroad",
        "field": "ai_tech",
        "event_dates": "Apr 28 - 29, 2027",
        "deadline_iso": "2027-03-08T07:59:00Z",
        "deadline_display": "Mar 8, 2027 (01:29 PM IST / Mar 7 11:59 PM PST)",
        "application_fee": "Free ($0)",
        "funding_badge": "LF Travel Fund: Flights + San Francisco Hotel + Transfers + US Visa Letter",
        "funding_breakdown": {
            "flights": "Coach round-trip airfare to San Francisco reimbursed via Linux Foundation Travel Fund",
            "stay": "San Francisco hotel accommodation (event dates + 1 night prior) + airport transfers covered",
            "visa": "Official Linux Foundation US visa invitation letter (3-day processing; visa fee not covered)",
            "pass_extras": "8,000 attendees, 700+ AI orgs; keynotes by Wharton Prof. Ethan Mollick (AI & Entrepreneurship) and LangChain CEO Harrison Chase"
        },
        "funding_chips": ["Flights Reimbursed", "SF Moscone Hotel", "US Visa Letter", "AI Agents & MCP", "$0 App Fee"],
        "fit_score": 97,
        "eligibility": "Open globally to students, AI workflow builders, and community contributors without corporate travel backing. Notified Mar 19.",
        "brief": "THE flagship global conference dedicated exclusively to AI Agents, MCP, multi-agent systems, and AI entrepreneurship (8,000 attendees at Moscone Center, SF; featuring Ethan Mollick, Harrison Chase, and Simon Willison).",
        "strategy": "Your #1 tech-conference bullseye for 2027. You already build real AI agent workflows and won 2nd place at Baidu's Global AI Hackathon. Highlight your practical vibe-coded/agentic products and IIM Bangalore entrepreneurship lens in the LF Travel Fund form.",
        "url": "https://events.linuxfoundation.org/agntcon-mcpcon-north-america/attend/travel-funding/",
        "tags": ["San Francisco", "AI Agents & MCP", "Ethan Mollick", "8K Attendees"]
    }
]


def _parse_deadline_iso(iso_str: str):
    if not iso_str:
        return None
    try:
        return datetime.fromisoformat(iso_str.replace("Z", "+00:00"))
    except Exception:
        return None


def _is_active(deadline_iso: str, min_hours: int = MIN_HOURS_REMAINING) -> bool:
    dt = _parse_deadline_iso(deadline_iso)
    if not dt:
        return False
    now_utc = datetime.now(timezone.utc)
    return dt > (now_utc + timedelta(hours=min_hours))


def scout_all_conferences():
    print("[*] Syncing Verified Fully-Funded Conferences (>24h cutoff, $0 Application Fee)...")
    active = [c for c in CURATED_CONFERENCES if _is_active(c.get("deadline_iso", ""), MIN_HOURS_REMAINING)]

    # Sort primarily by soonest deadline, breaking ties by highest fit score
    active.sort(
        key=lambda x: (
            _parse_deadline_iso(x.get("deadline_iso")) or datetime.max.replace(tzinfo=timezone.utc),
            -(x.get("fit_score") or 0),
        )
    )

    os.makedirs(DATA_DIR, exist_ok=True)
    with open(CONFERENCES_JSON, "w") as f:
        json.dump(active, f, indent=2)

    js_payload = f"window.RADAR_CONFERENCES_DATA = {json.dumps(active, indent=2)};\n"
    os.makedirs(DASHBOARD_DIR, exist_ok=True)
    with open(os.path.join(DASHBOARD_DIR, "conferences_data.js"), "w") as f:
        f.write(js_payload)
    with open(os.path.join(BASE_DIR, "conferences_data.js"), "w") as f:
        f.write(js_payload)

    abroad_n = sum(1 for c in active if c.get("region") == "abroad")
    india_n = sum(1 for c in active if c.get("region") == "india")
    print(f"[+] Conferences tab synced cleanly: {len(active)} active entries (abroad={abroad_n}, india={india_n}).")
    return active


if __name__ == "__main__":
    scout_all_conferences()
