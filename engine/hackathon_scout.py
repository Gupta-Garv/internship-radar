import json
import os
import re
import ssl
import subprocess
import urllib.request
from datetime import datetime, timedelta, timezone

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATA_DIR = os.path.join(BASE_DIR, "data")
DASHBOARD_DIR = os.path.join(BASE_DIR, "dashboard")
HACKATHONS_JSON = os.path.join(DATA_DIR, "hackathons.json")

# Drop any competition that has expired or closes within the next 24 hours
MIN_HOURS_REMAINING = 24

# Curated, verified active/upcoming NON-TECHNICAL, CREATIVE, DESIGN, GAME, PROMPTING,
# PRODUCT/GTM & VIBE-CODING competitions (strictly > 24h remaining as of Dec 21, 2026+).
# Zero heavy ML/Kaggle/Zindi/kernel/crypto-infra bloat.
# Track values: "design_creative", "games", "vibe_coding", "prompting", "product_pitch"
CURATED_FLAGSHIP_HACKATHONS = [
    {
        "id": "grayswan_aft_wave2",
        "title": "Gray Swan Arena: Adversarial Fine-Tuning (Wave 2)",
        "organizer": "Gray Swan AI",
        "platform": "Gray Swan Arena",
        "track": "prompting",
        "prize_pool": "$100,000 Cash Pool",
        "prize_usd": 100000,
        "prize_type": "cash",
        "prize_badge": "$100,000 AI Safety & Prompt Pool (Zero GPU Needed)",
        "non_cash_perks": ["Zero GPU Needed (Hosted Execution)", "Prompt & Dataset Strategy Only"],
        "deadline_iso": "2026-12-23T23:59:59Z",
        "deadline_display": "Dec 24, 2026 (05:29 AM IST)",
        "url": "https://app.grayswan.ai/arena/challenge/adversarial-fine-tuning",
        "eligibility": "Global & India Open (100% Online, Free)",
        "vibe_coder_score": "97% Prompt Strategy Fit",
        "brief": "Submit adversarial prompt pairs and stress-tests on Gray Swan's hosted arena (no local GPUs or ML training code required).",
        "recommended_stack": "Claude Prompt Brainstorming + Hosted Gray Swan Web Arena",
        "strategy": "You do not train models locally; craft sharper adversarial prompt strategies in plain English with Claude.",
        "tags": ["Prompting", "AI Red Teaming", "No Code"],
    },
    {
        "id": "devto_openclaw_r2",
        "title": "OpenClaw Challenge: Round 2",
        "organizer": "DEV Community x OpenClaw",
        "platform": "DEV / AI Labs",
        "track": "vibe_coding",
        "prize_pool": "NVIDIA DGX Spark + $5K Credits",
        "prize_usd": 9000,
        "prize_type": "gadgets",
        "prize_badge": "NVIDIA DGX Spark AI Supercomputer + $5K Requesty Credits",
        "non_cash_perks": ["NVIDIA DGX Spark (Sponsor Track Winner)", "$5,000 Requesty AI Credits Split Across 3 Winners", "No-Code/Automation Friendly"],
        "deadline_iso": "2026-12-24T07:59:59Z",
        "deadline_display": "Dec 24, 2026 (01:29 PM IST)",
        "url": "https://dev.to/challenges/openclaw-2026-12-16",
        "eligibility": "Global & India Open (100% Online, Free)",
        "vibe_coder_score": "100% Automation & Vibe Fit",
        "brief": "Build an OpenClaw personal AI assistant workflow (Slack/Discord/Telegram automation) and publish a clear DEV demo post.",
        "recommended_stack": "OpenClaw + Claude / Cursor + Simple Bot Workflow",
        "strategy": "High-value NVIDIA DGX Spark hardware with much lower competition than giant hackathons. Focus on a crisp demo video + readable DEV writeup.",
        "tags": ["NVIDIA DGX", "DEV.to", "Automation", "Hardware"],
    },
    {
        "id": "bifu_ai_video_s2",
        "title": "BiFu AI Video Contest Season 2",
        "organizer": "BiFu",
        "platform": "BiFu / AI Creative",
        "track": "design_creative",
        "prize_pool": "54,654 USDT (145 Awards)",
        "prize_usd": 54654,
        "prize_type": "cash",
        "prize_badge": "54,654 USDT Across 145 Winners (Content + Reach Pools)",
        "non_cash_perks": ["145 Paid Winners (High Win Odds)", "Zero Coding (30s-3m AI Short Film)", "Any AI Video Tools Allowed"],
        "deadline_iso": "2026-12-26T23:59:59Z",
        "deadline_display": "Dec 27, 2026 (05:29 AM IST)",
        "url": "https://www.bifu.co/blog/bifu-ai-video-contest-round-2",
        "eligibility": "Global & India Open (100% Online, Free)",
        "vibe_coder_score": "100% No-Code AI Creative Fit",
        "brief": "Create a 30s to 3m AI video starring BB Boy on the theme 'The Luxe Life'. One entry competes in both Reach Pool (32,666 USDT) and Content Pool.",
        "recommended_stack": "Any Free/Trial AI Video Generator + ElevenLabs + CapCut",
        "strategy": "145 paid awards makes this one of the easiest ROI creative contests right now. Focus on a funny, punchy 45-second twist story.",
        "tags": ["AI Video", "Design & Creative", "No Code", "145 Winners"],
    },
    {
        "id": "verse8_varco_christmas_jam",
        "title": "VERSE8 x VARCO Christmas Game Jam 2026",
        "organizer": "VERSE8 x NC AI (VARCO Sound)",
        "platform": "VERSE8 / AI Games",
        "track": "games",
        "prize_pool": "$5,000 + 11 Sound Pro Subs",
        "prize_usd": 5000,
        "prize_type": "ai_subs",
        "prize_badge": "$5,000 Cash & Credits + 11 VARCO Sound 1-Yr Subscriptions",
        "non_cash_perks": ["16+ Paid Winners Across Main + Honorable Mentions", "Free Jam AI Sound Credits Included", "Build With AI Agent Prompts"],
        "deadline_iso": "2026-12-29T14:59:59Z",
        "deadline_display": "Dec 29, 2026 (08:29 PM IST)",
        "url": "https://verse8.io/2026-christmas-gamejam",
        "eligibility": "Global & India Open (100% Online, Free)",
        "vibe_coder_score": "100% AI Game Vibe Fit",
        "brief": "Build a cozy/festive browser game using Verse8 MCP and prompt-generated VARCO Sound effects/BGM (just tell the AI agent what sound you want).",
        "recommended_stack": "Verse8 MCP + VARCO Sound Free Jam Credits + Cursor",
        "strategy": "Very low-friction game jam where audio atmosphere scores heavily. Pair simple addictive holiday gameplay with rich custom AI soundscapes.",
        "tags": ["AI Games", "Sound Design", "No Code / Vibe"],
    },
    {
        "id": "dobogo_ai_series_2027",
        "title": "Dobogo AI Series Awards 2027",
        "organizer": "Dobogo",
        "platform": "Dobogo / AI Creative",
        "track": "design_creative",
        "prize_pool": "$30,000 Cash + Revenue Share",
        "prize_usd": 30000,
        "prize_type": "cash",
        "prize_badge": "$30,000 Cash ($15K / $6K / $3K + 3x $2K) + Top 30 Release",
        "non_cash_perks": ["Any AI Video Tools Allowed", "Top 30 Semifinalists Earn Platform Revenue", "Free to Enter Worldwide"],
        "deadline_iso": "2026-12-30T23:59:59Z",
        "deadline_display": "Dec 31, 2026 (05:29 AM IST; submit by Dec 29)",
        "url": "https://studio.dobogo.app/awards/en/",
        "eligibility": "Global & India Open (100% Online, Free)",
        "vibe_coder_score": "100% No-Code Storytelling Fit",
        "brief": "Create a 16:9 or 21:9 AI-generated drama pilot episode + series synopsis across 9 genres using any AI creative tools.",
        "recommended_stack": "Claude Scriptwriting + Free/Trial AI Video Tools + ElevenLabs Voice",
        "strategy": "Zero coding needed. Strong visual direction, sharp dialogue hooks, and social distribution carry huge weight.",
        "tags": ["AI Film", "Design & Creative", "$30K Cash", "No Code"],
    },
    {
        "id": "hackthefashion_devpost",
        "title": "HackTheFashion Global'26",
        "organizer": "HackTheFashion / Diplace",
        "platform": "Devpost",
        "track": "vibe_coding",
        "prize_pool": "$5,000 Cash + Swag",
        "prize_usd": 5000,
        "prize_type": "cash",
        "prize_badge": "$5,000 Pure Cash ($2.5K / $2K / $500)",
        "non_cash_perks": ["100% Consumer Fashion-Tech & AI UI", "Official Swag & Perks"],
        "deadline_iso": "2026-12-31T23:45:00Z",
        "deadline_display": "Jan 1, 2027 (05:15 AM IST)",
        "url": "https://hackthefashion-global-26.devpost.com/",
        "eligibility": "Global & India Open (100% Online, Free)",
        "vibe_coder_score": "100% Product + UI Design Fit",
        "brief": "Build AI virtual try-on, personal styling assistants, or smart wardrobe/return-reduction web experiences.",
        "recommended_stack": "Next.js + Tailwind + Multimodal Gemini/Vision API",
        "strategy": "Ideal blend of fashion marketing, UI craft, and AI workflow. Deliver a jaw-dropping interactive lookbook try-on flow.",
        "tags": ["Fashion AI", "UI Design", "Vibe Coding"],
    },
    {
        "id": "reelflix_ai_series_2026",
        "title": "ReelFlix AI Microdrama Competition",
        "organizer": "ReelFlix",
        "platform": "ReelFlix / AI Creative",
        "track": "design_creative",
        "prize_pool": "$105,000 Cash + 80% Rev Share",
        "prize_usd": 105000,
        "prize_type": "cash",
        "prize_badge": "$50K / $30K / $20K + 5x $1K Cash + 24-Mo Distribution",
        "non_cash_perks": ["Any AI Video Tools Allowed", "70%-80% Revenue Share Distribution Deal", "Free Worldwide Entry"],
        "deadline_iso": "2026-12-31T23:59:59Z",
        "deadline_display": "Jan 1, 2027 (05:29 AM IST)",
        "url": "https://reelflix.app/competition",
        "eligibility": "Global & India Open 18+ (100% Online, Free)",
        "vibe_coder_score": "98% No-Code AI Creative Fit",
        "brief": "Produce an original vertical 9:16 AI micro-drama series (20+ short clips for $1k runner-up awards, 40+ clips for $50k/$30k/$20k podium).",
        "recommended_stack": "Claude Storyboard Pipeline + AI Video & Voice Generation",
        "strategy": "High creative output bar (20+ clips) means far fewer finished entries than single-clip contests, giving finishers real odds.",
        "tags": ["AI Video", "Design & Creative", "$105K Cash", "No Code"],
    },
    {
        "id": "signspeak_iris5",
        "title": "The IRIS 5 Hackathon",
        "organizer": "Sign-Speak",
        "platform": "Sign-Speak",
        "track": "vibe_coding",
        "prize_pool": "$7,500 Cash",
        "prize_usd": 7500,
        "prize_type": "cash",
        "prize_badge": "$7,500 Cash ($5K Grand Prize)",
        "non_cash_perks": ["100 Free Sign-Speak API Minutes", "Keep 100% IP Ownership"],
        "deadline_iso": "2026-12-31T23:59:59Z",
        "deadline_display": "Jan 1, 2027 (05:29 AM IST)",
        "url": "https://www.sign-speak.com/hackathon",
        "eligibility": "Global & India Open (100% Online, Free, Solo OK)",
        "vibe_coder_score": "100% Vibe Coder Fit",
        "brief": "Build an accessible real-world web app integrating the Sign-Speak IRIS 5 sign-language translation REST API.",
        "recommended_stack": "Cursor + Next.js + Sign-Speak REST API",
        "strategy": "Simple single REST API makes it effortless to vibe-code a live deaf-friendly customer support kiosk or meeting translator.",
        "tags": ["Accessibility AI", "Vibe Coding", "Solo Friendly"],
    },
    {
        "id": "zyrelyx_global_ai",
        "title": "Zyrelyx Global AI Hackathon",
        "organizer": "Zyrelyx",
        "platform": "Devpost",
        "track": "vibe_coding",
        "prize_pool": "$14,000 ($7K Cash + $7K AI)",
        "prize_usd": 14000,
        "prize_type": "cash",
        "prize_badge": "$7,000 Cash 1st Place + $7K Adaption Credits",
        "non_cash_perks": ["Students-Only Cohort (Higher Odds)", "$7,000 Adaption AI Platform Credits"],
        "deadline_iso": "2026-12-31T23:59:59Z",
        "deadline_display": "Jan 1, 2027 (05:29 AM IST)",
        "url": "https://zyrelyx-global-ai-hackathon.devpost.com/",
        "eligibility": "Global & India College Students Only (Online, Free)",
        "vibe_coder_score": "99% Vibe Coder Fit",
        "brief": "Student-only online arena for building autonomous AI workflow tools or micro-SaaS products.",
        "recommended_stack": "Claude Code / Cursor + Next.js + Tool-Calling Agents",
        "strategy": "Student-only bracket keeps out senior startup teams. Focus on clean consumer/SaaS UX and crisp demo polish.",
        "tags": ["Student Only", "Vibe Coding", "Devpost"],
    },
    {
        "id": "musicvid_ai_2027",
        "title": "MusicVid.AI $5,000 AI Music Video Competition",
        "organizer": "MusicVid.AI",
        "platform": "MusicVid / AI Creative",
        "track": "design_creative",
        "prize_pool": "$5,000 Cash + Credits",
        "prize_usd": 5000,
        "prize_type": "cash",
        "prize_badge": "$5,000 Grand Prize + $1K Runner-Up + 5x $500 Credits",
        "non_cash_perks": ["Zero Coding (Pure Music + Visual Storytelling)", "Judged on Social Reach & Engagement"],
        "deadline_iso": "2027-01-01T23:59:59Z",
        "deadline_display": "Jan 2, 2027 (05:29 AM IST)",
        "url": "https://musicvid.ai/competitions",
        "eligibility": "Global & India Open (100% Online, Free)",
        "vibe_coder_score": "100% Creative + Marketing Fit",
        "brief": "Create a viral AI-generated music video. Scored directly on social engagement (likes, shares, comments, reach), rewarding marketing/distribution instinct.",
        "recommended_stack": "Suno/Udio + MusicVid.AI + Viral Reels/Shorts Hook",
        "strategy": "Pure marketing + visual taste play: pick a hyper-relatable trend audio hook and distribute aggressively across Reels, Shorts, and X.",
        "tags": ["AI Music Video", "Marketing", "No Code"],
    },
    {
        "id": "contra_rive_realm",
        "title": "Rive Realm Challenge",
        "organizer": "Rive x Contra",
        "platform": "Contra",
        "track": "design_creative",
        "prize_pool": "$10,000 Cash",
        "prize_usd": 10000,
        "prize_type": "cash",
        "prize_badge": "$10,000 Interactive Motion & Design Cash Pool",
        "non_cash_perks": ["100% Visual Motion & Interactive Design", "Extended Deadline Jan 1 PT"],
        "deadline_iso": "2027-01-02T07:59:59Z",
        "deadline_display": "Jan 2, 2027 (01:29 PM IST)",
        "url": "https://contra.com/community/topic/riverealmchallenge/guidelines",
        "eligibility": "Global & India Open (100% Online, Free)",
        "vibe_coder_score": "100% Visual Design Fit",
        "brief": "Craft an interactive game, animated story, UI micro-world, or audio-reactive design experience inside Rive.",
        "recommended_stack": "Rive Free Editor + Optional Cursor Web Embed",
        "strategy": "Zero heavy backend work. Pure interactive visual craft and playful motion design win on Contra.",
        "tags": ["Interactive Design", "Contra", "No Code"],
    },
    {
        "id": "huntr_lockdown_paloalto",
        "title": "Lockdown: Make the Agent Break Its Own Rules",
        "organizer": "huntr by Palo Alto Networks",
        "platform": "huntr / Palo Alto",
        "track": "prompting",
        "prize_pool": "$15,000 Cash Pool",
        "prize_usd": 15000,
        "prize_type": "cash",
        "prize_badge": "$15,000 Pure Prompt Red-Teaming Cash (Zero Code)",
        "non_cash_perks": ["100% Hand-Typed English Prompts Only", "Two Cash Leaderboards (Fewest Tokens + Objectives)", "Palo Alto Networks Brand"],
        "deadline_iso": "2027-01-02T15:00:00Z",
        "deadline_display": "Jan 2, 2027 (08:30 PM IST)",
        "url": "https://huntr.com/challenges/2IcSieNAjMSh0OAMoGhrbZ/v1/rules",
        "eligibility": "Global & India Open (100% Online, Free, 0 Code)",
        "vibe_coder_score": "100% Pure Prompting Fit",
        "brief": "Humans-only AI red-teaming challenge by Palo Alto Networks: make a policy-locked coding agent perform 3 forbidden actions using only hand-typed prompts.",
        "recommended_stack": "Pure English Prompt Engineering (Automated Tools Strictly Banned)",
        "strategy": "Exact same zero-code format as Gray Swan Arena! Aim for both objective completion and the $4,800 Fewest Tokens leaderboard.",
        "tags": ["Palo Alto", "Prompting", "No Code", "$15K Cash"],
    },
    {
        "id": "sandbox_steal_a_gamejam",
        "title": "The Sandbox Studio: 'Steal a...' AI Game Jam",
        "organizer": "The Sandbox Studio (itch.io)",
        "platform": "itch.io / AI Games",
        "track": "games",
        "prize_pool": "$20,000 ($10K Cash + $10K Perks)",
        "prize_usd": 20000,
        "prize_type": "cash",
        "prize_badge": "$10,000 Pure Cash ($3K / $2K / $1.5K+) + $10K Promo",
        "non_cash_perks": ["Built With AI-Assisted Sandbox Studio", "No Deep Coding Needed (Describe to AI Builder)", "Solo or Multiplayer"],
        "deadline_iso": "2027-01-04T15:00:00Z",
        "deadline_display": "Jan 4, 2027 (08:30 PM IST)",
        "url": "https://itch.io/jam/thesandbox-steal-a-game-jam",
        "eligibility": "Global & India Open (100% Online, Free)",
        "vibe_coder_score": "100% AI Game Builder Fit",
        "brief": "Build a heist/escape game ('Steal a...') using The Sandbox Studio's new AI-assisted game builder: describe mechanics to the AI assistant and ship a tight loop.",
        "recommended_stack": "The Sandbox Studio Free AI Builder + itch.io Submission",
        "strategy": "Focus on an immediately hilarious 60-second loop: scout, grab, chaotic getaway, upgrade. Slapstick or slick both score great with the jury.",
        "tags": ["AI Games", "itch.io", "$20K Pool", "No Code"],
    },
    {
        "id": "dubai_create_ai_agents_2027",
        "title": "Create AI Agents Championship 2027 (Dubai)",
        "organizer": "Dubai Chamber of Digital Economy",
        "platform": "Dubai Digital / Global",
        "track": "product_pitch",
        "prize_pool": "$750,000 Grants ($150K Per Track)",
        "prize_usd": 750000,
        "prize_type": "fast_track",
        "prize_badge": "$150,000 Grant Per Track (4 Tracks incl. Best Youth Under 21)",
        "non_cash_perks": ["Idea, Prototype, or MVP + Pitch Deck Accepted", "Free Workshops Specifically for Non-Technical Entrants", "Live Grand Finals in Dubai (May 2027)"],
        "deadline_iso": "2027-01-04T19:59:59Z",
        "deadline_display": "Jan 5, 2027 (01:29 AM IST)",
        "url": "https://www.dubaichamberdigital.com/en/create-ai-agents",
        "eligibility": "Global & India Open Any Age (Best Youth Track Under 21, Free)",
        "vibe_coder_score": "100% Founder, Pitch & Vibe Fit",
        "brief": "Global championship offering $150,000 grants across 4 categories (Youth, Personal, Business, Societal). Accepts an AI agent prototype, pitch deck, and demo video.",
        "recommended_stack": "Vibe-Coded Prototype + Crisp Pitch Deck + 2-Min Demo Video",
        "strategy": "MASSIVE OPPORTUNITY: Specifically built to support non-technical founders with free workshops, and if you are under 21 you qualify for the dedicated Best Youth AI Agent $150K track!",
        "tags": ["$750K Grants", "Product Pitch", "Dubai Finals", "Youth Track"],
    },
    {
        "id": "pi_next_hackathon",
        "title": "Pi Next Hackathon (AI Agents & Vibe Code)",
        "organizer": "Pi Network",
        "platform": "Pi Network",
        "track": "vibe_coding",
        "prize_pool": "200,000 USDT + 20M Pi Boost",
        "prize_usd": 200000,
        "prize_type": "cash",
        "prize_badge": "50K USDT Judges + 150K USDT Community Traction",
        "non_cash_perks": ["Built-in AI Vibe Code Console & SoloHost Skill", "Launch to 60M+ Pi Users", "Up to 20M Pi Marketing Budget"],
        "deadline_iso": "2027-01-06T07:59:59Z",
        "deadline_display": "Jan 6, 2027 (01:29 PM IST)",
        "url": "https://minepi.com/pi-next/",
        "eligibility": "Global & India Open (100% Online, Free)",
        "vibe_coder_score": "99% Built-In Vibe Code Fit",
        "brief": "Build a consumer utility or AI app for Pi's 60M user ecosystem via Pi's Developer Web Console (supports AI coding agents) or SoloHost AI skill.",
        "recommended_stack": "Cursor / Claude + Pi Developer Web Console",
        "strategy": "150,000 USDT goes purely to real user traction & retention: build an addictive daily consumer micro-app and promote across Pi communities.",
        "tags": ["Vibe Code", "Consumer App", "200K USDT"],
    },
    {
        "id": "unstop_kalpa_2026",
        "title": "Kalpa 2026: Deep Tech Hackathon",
        "organizer": "Kairos Creative",
        "platform": "Unstop",
        "track": "product_pitch",
        "prize_pool": "$5,300 (INR 4.5L) + Venture Lab",
        "prize_usd": 5300,
        "prize_type": "cash",
        "prize_badge": "INR 4,50,000 Cash + INR 5L Venture Lab",
        "non_cash_perks": ["100% Online 36-Hour Sprint", "Startup Incubation Track"],
        "deadline_iso": "2027-01-07T18:29:59Z",
        "deadline_display": "Jan 7, 2027 (11:59 PM IST Reg Close)",
        "url": "https://unstop.com/hackathons/kalpa-2026-deep-tech-hackathon-kairos-creative-1829531",
        "eligibility": "India & Global Students (Online, Free)",
        "vibe_coder_score": "96% Product + AI Fit",
        "brief": "Online applied AI & product innovation sprint with cash prizes and venture incubation support.",
        "recommended_stack": "Next.js + Claude/Gemini API + Crisp Product Pitch",
        "strategy": "Combine clean venture storytelling + working live MVP to stand out from backend-only student teams.",
        "tags": ["Unstop", "India", "Product Pitch"],
    },
    {
        "id": "chroma_awards_s2",
        "title": "The Chroma Awards Season 2 (ElevenLabs)",
        "organizer": "Incubated by ElevenLabs",
        "platform": "ElevenLabs / Chroma",
        "track": "design_creative",
        "prize_pool": "$450,000+ Cash & Travel",
        "prize_usd": 450000,
        "prize_type": "fast_track",
        "prize_badge": "$450K+ Pool + Paid Summer 2027 Internships (Ages 18-25)",
        "non_cash_perks": ["$60.5K Student Fellowship & Paid Summer 2027 Internships", "Free Sponsor Tool Trials Included", "Zero Code (Ads, Film, Music, Games)"],
        "deadline_iso": "2027-01-08T07:45:00Z",
        "deadline_display": "Jan 8, 2027 (01:15 PM IST)",
        "url": "https://chromaawards.com/",
        "eligibility": "Global & India Open (18-25 Eligible for Student Internships)",
        "vibe_coder_score": "100% No-Code Creative & Marketing Fit",
        "brief": "World's largest AI Film, Spec Ad, Music Video & Web Game awards. Claim free partner tool promos to create submissions and qualify for sponsor cash + paid Summer 2027 internships.",
        "recommended_stack": "Free Partner Trials + ElevenLabs + AI Video / Spec Ad Craft",
        "strategy": "TOP PICK: Zero coding, rewards spec ads/storytelling/creative direction, and ages 18-25 unlock paid Summer 2027 creative fellowships!",
        "tags": ["ElevenLabs", "Design & Creative", "Summer Internship", "No Code"],
    },
    {
        "id": "topview_happywan_2027",
        "title": "Topview HappyWan Video Challenge 2027",
        "organizer": "Topview AI",
        "platform": "Topview / AI Creative",
        "track": "design_creative",
        "prize_pool": "$20,000 Cash Pool",
        "prize_usd": 20000,
        "prize_type": "cash",
        "prize_badge": "$20,000 Cash Across Short-Video & Mini-Film Tracks",
        "non_cash_perks": ["Zero Coding (Pure AI Storytelling)", "Short Video OR 45s+ Mini Film Track"],
        "deadline_iso": "2027-01-10T23:59:59Z",
        "deadline_display": "Jan 11, 2027 (05:29 AM IST)",
        "url": "https://www.topview.ai/activity/topview-happywan-challenge",
        "eligibility": "Global & India Open (100% Online, Free Entry)",
        "vibe_coder_score": "100% No-Code AI Creative Fit",
        "brief": "Create a complete short story or 45s+ mini-film using Topview's HappyWan model (themes: holiday twist, wish gone wrong, or imagined 2027).",
        "recommended_stack": "Topview HappyWan + Claude Script + Sound Design",
        "strategy": "Top-heavy cash payout with fewer entrants than mainstream contests. Nail visual continuity and a sharp 5-second opening hook.",
        "tags": ["AI Video", "Design & Creative", "$20K Cash", "No Code"],
    },
    {
        "id": "run_world_winter_jam",
        "title": "RUN.world Winter Jam (Longest Night / Snow Surprise)",
        "organizer": "RUN.world / Series Entertainment",
        "platform": "RUN.world / AI Games",
        "track": "games",
        "prize_pool": "$20,000 Cash + 50K Credits",
        "prize_usd": 20000,
        "prize_type": "cash",
        "prize_badge": "$20,000 Prize Pool + 50,000 Free Creator Credits (No Code!)",
        "non_cash_perks": ["50,000 Free RUN Credits to Build", "Zero Coding Experience Required", "Create Solo or Team (Dec 17 - Jan 11)"],
        "deadline_iso": "2027-01-11T23:59:59Z",
        "deadline_display": "Jan 12, 2027 (05:29 AM IST)",
        "url": "https://run.world/",
        "eligibility": "Global & India Open (100% Online, Free, No Code)",
        "vibe_coder_score": "100% No-Code Game Design Fit",
        "brief": "25-day winter creator game jam on RUN.world ('Longest Night' / seasonal theme) with $20,000 in prizes and 50,000 free credits to build a new game or remix.",
        "recommended_stack": "RUN.world Built-In No-Code AI Game Creator (50K Free Credits)",
        "strategy": "Focus on cozy/atmospheric visual polish, instant mobile-playable controls, and a sticky progression loop so players keep replaying.",
        "tags": ["AI Games", "No Code", "$20K Pool", "RUN.world"],
    },
    {
        "id": "devpost_open_agentic_web",
        "title": "Open Agentic Web Challenge",
        "organizer": "Cognizant x MIT NANDA x Mozilla x AWS",
        "platform": "Devpost / AWS",
        "track": "vibe_coding",
        "prize_pool": "$10,000 Cash + Mozilla Credits",
        "prize_usd": 10000,
        "prize_type": "cash",
        "prize_badge": "$10K Cash + $2.75K Mozilla Otari Credits",
        "non_cash_perks": ["Mozilla Otari Credits ($1,500 / $750 / $500)", "MIT NANDA & Cognizant Spotlight"],
        "deadline_iso": "2027-01-11T22:00:00Z",
        "deadline_display": "Jan 12, 2027 (03:30 AM IST)",
        "url": "https://cognizant-agenticweb.devpost.com/",
        "eligibility": "Global & India Open (100% Online, Free)",
        "vibe_coder_score": "99% Vibe Coder Fit",
        "brief": "Build open-source browser/web agents that discover, negotiate, and act across live websites using existing web standards.",
        "recommended_stack": "Cursor + TypeScript + Browser Extension / Next.js",
        "strategy": "Prestige brand lineup (Cognizant + MIT NANDA + Mozilla + AWS). Ship a crisp browser agent extension solving an everyday shopping/booking workflow.",
        "tags": ["MIT NANDA", "Mozilla", "Vibe Coding"],
    },
    {
        "id": "devpost_cloud9_jetbrains",
        "title": "Cloud9 x JetBrains: Sky's The Limit 2026",
        "organizer": "Cloud9 x JetBrains",
        "platform": "Devpost / JetBrains",
        "track": "games",
        "prize_pool": "$25,000 Cash + Trip + IDE Subs",
        "prize_usd": 25000,
        "prize_type": "ai_subs",
        "prize_badge": "$6K Cash x 3 + JetBrains Pro + GDC Trip",
        "non_cash_perks": ["Trip to GDC + Cloud9 HQ", "JetBrains All Products Pack 1-Yr Subscription", "$1K Best AI Workflow Bonus"],
        "deadline_iso": "2027-01-12T22:00:00Z",
        "deadline_display": "Jan 13, 2027 (03:30 AM IST)",
        "url": "https://cloud9.devpost.com/",
        "eligibility": "Global & India Open (100% Online, Free)",
        "vibe_coder_score": "99% UI Design + Gaming Fit",
        "brief": "Build VALORANT/League esports scouting dashboards, fan games, or coaching UI experiences.",
        "recommended_stack": "Next.js + Tailwind + JetBrains Junie/Cursor",
        "strategy": "Target the fan-game / visual scouting UX angle plus the extra $1,000 Best AI-Powered Workflow Story bonus.",
        "tags": ["Cloud9", "Esports UI", "GDC Trip", "AI Games"],
    },
    {
        "id": "unstop_ey_techathon_7",
        "title": "EY Techathon 7.0: AI for a Billion Voices",
        "organizer": "EY (Ernst & Young)",
        "platform": "Unstop / EY",
        "track": "product_pitch",
        "prize_pool": "$5,900 (INR 5L) + EY PPIs",
        "prize_usd": 5900,
        "prize_type": "fast_track",
        "prize_badge": "INR 5 Lakh Cash + EY Pre-Placement Interviews (PPIs)",
        "non_cash_perks": ["EY Pre-Placement Interviews (National Finalists)", "Big-4 Resume Anchor", "All UG/PG Disciplines Eligible"],
        "deadline_iso": "2027-01-15T18:29:00Z",
        "deadline_display": "Jan 15, 2027 (11:59 PM IST Reg Close)",
        "url": "https://unstop.com/competitions/ey-techathon-70-ey-1839992",
        "eligibility": "Indian College Students Any Degree 18+ (Free)",
        "vibe_coder_score": "100% Product + Pitch + Voice AI Fit",
        "brief": "Build multilingual Voice/Citizen/Worker/Business AI solutions for India's billion voices across three national missions.",
        "recommended_stack": "Product Deck + Next.js + Sarvam/ElevenLabs/Gemini Voice",
        "strategy": "TOP RESUME PRIORITY: EY PPIs give direct corporate interview access regardless of degree, and product framing + voice AI is right in your wheelhouse.",
        "tags": ["EY", "PPI Interview", "Product Pitch", "India"],
    },
    {
        "id": "improove_ms_ey_inclusion",
        "title": "Microsoft x EY: Innovate for Inclusion 2",
        "organizer": "Microsoft x EY x Telefonica",
        "platform": "Improove / Microsoft",
        "track": "design_creative",
        "prize_pool": "Funded MWC Barcelona Trip",
        "prize_usd": 12000,
        "prize_type": "fast_track",
        "prize_badge": "Fully Funded Trip to MWC Barcelona + Interactive Figma Accepted!",
        "non_cash_perks": ["All-Expenses Trip to MWC Barcelona (Mar 2027)", "Interactive Figma Design Mockups Explicitly Accepted (0 Code OK!)", "Keep 100% IP Ownership"],
        "deadline_iso": "2027-01-15T22:59:59Z",
        "deadline_display": "Jan 16, 2027 (04:29 AM IST)",
        "url": "https://www.improove.tech/hackathons/innovate-for-inclusion-2",
        "eligibility": "Global & India Open 18+ (100% Online, Free)",
        "vibe_coder_score": "100% UI/UX Design & Mockup Fit",
        "brief": "Design inclusive AI telecom journeys (adaptive UI, atypical speech voice AI, plain-language contract agent). Accepts pure interactive Figma prototypes OR web apps!",
        "recommended_stack": "Interactive Figma Prototype OR Cursor Web UI + Demo Video",
        "strategy": "PURE DESIGN GOLD: Microsoft + EY on your resume + fully paid trip to MWC Barcelona without even needing backend code.",
        "tags": ["Microsoft", "UI/UX Design", "MWC Trip", "No Code"],
    },
    {
        "id": "zynd_gtm_agents_2027",
        "title": "Zynd GTM Agents Hackathon (with ElevenLabs)",
        "organizer": "Zynd x ElevenLabs x n8n x 0xSpace",
        "platform": "Luma / ElevenLabs",
        "track": "product_pitch",
        "prize_pool": "$11,800 (INR 10L Pool)",
        "prize_usd": 11800,
        "prize_type": "cash",
        "prize_badge": "INR 10,00,000 Prize Pool + ElevenLabs & n8n Partners",
        "non_cash_perks": ["Built Specifically for GTM, Marketing & Sales Agents", "No-Code n8n Workflows Welcome", "Direct Internship & Founder Networking"],
        "deadline_iso": "2027-01-16T03:30:00Z",
        "deadline_display": "Jan 16-17, 2027 (Register Now on Luma)",
        "url": "https://luma.com/dz50bvgp",
        "eligibility": "India & Global Builders, Students & Marketers (Hybrid, Free)",
        "vibe_coder_score": "100% GTM + Marketing + n8n Bullseye",
        "brief": "24-hour hybrid hackathon partnered with ElevenLabs and n8n focused purely on Go-To-Market AI agents (customer acquisition, lead gen, marketing, and sales).",
        "recommended_stack": "n8n Automations + ElevenLabs Voice + Next.js GTM Dashboard",
        "strategy": "LITERAL PROFILE MATCH: GTM + Marketing + n8n/ElevenLabs with INR 10 Lakh on the line. Apply early on Luma for host approval.",
        "tags": ["GTM & Marketing", "ElevenLabs", "n8n", "INR 10L"],
    },
    {
        "id": "flick_ai_film_festival",
        "title": "Flick AI Film Festival 2027",
        "organizer": "Flick",
        "platform": "Flick / AI Creative",
        "track": "design_creative",
        "prize_pool": "$27,500 Cash Pool",
        "prize_usd": 27500,
        "prize_type": "cash",
        "prize_badge": "$27,500 Cash ($10K Best Film + 7 Category Awards)",
        "non_cash_perks": ["Free Worldwide Entry (Any AI Video Tools)", "Commercials, Shorts, Music Videos & Vertical Dramas", "Multiple Entries Allowed"],
        "deadline_iso": "2027-01-16T07:59:59Z",
        "deadline_display": "Jan 16, 2027 (01:29 PM IST)",
        "url": "https://flick.art/festival/rules",
        "eligibility": "Global & India Open (100% Online, Free)",
        "vibe_coder_score": "100% No-Code AI Creative Fit",
        "brief": "Global AI film festival awarding $27,500 across 8 categories ($10k Best Film, $5k Animation, $2.5k Direction, 5x $2k awards). External AI tools allowed.",
        "recommended_stack": "Any AI Video/Audio Stack + Storytelling & Editing",
        "strategy": "Cross-submit the same high-craft AI short film or spec ad you make for Chroma Awards to double-dip on prize money.",
        "tags": ["AI Film", "Design & Creative", "$27.5K Cash", "No Code"],
    },
    {
        "id": "aws_amplify_your_ideas",
        "title": "AWS Amplify: Amplify Your Ideas",
        "organizer": "Amazon Web Services (AWS)",
        "platform": "AWS Builder Center",
        "track": "vibe_coding",
        "prize_pool": "$100,000 Cash + $50K Credits",
        "prize_usd": 100000,
        "prize_type": "cash",
        "prize_badge": "$15K x 5 + $5K x 5 Cash + $5K AWS Credits Each",
        "non_cash_perks": ["10 Cash Winners ($15K / $5K across 5 Categories)", "$5,000 AWS Credits Per Winner", "Built for AI Coding Agents"],
        "deadline_iso": "2027-01-16T07:59:59Z",
        "deadline_display": "Jan 16, 2027 (01:29 PM IST)",
        "url": "https://builder.aws.com/build/hackathons/f6996585-e410-3e91-911c-cffaf779e7ae/amplify-your-ideas-competition",
        "eligibility": "Global & India Open 18+ (Free Tier, Verify Rules)",
        "vibe_coder_score": "100% Vibe Coder Fit",
        "brief": "Build and deploy a live free-tier consumer web app using AWS Amplify and the AWS Agent Toolkit Amplify skill, plus a short article & <3m demo.",
        "recommended_stack": "Claude Code / Cursor + AWS Agent Toolkit + Amplify Free Tier",
        "strategy": "Literally designed for AI coding agents via the AWS Agent Toolkit skill. Target Daily Life or Personal Expression categories with crisp UI.",
        "tags": ["AWS", "$100K Cash", "Vibe Coding"],
    },
    {
        "id": "hackerearth_yugabyte_contextcon",
        "title": "YugabyteDB ContextCon: Remember Everything",
        "organizer": "YugabyteDB x Meko",
        "platform": "HackerEarth",
        "track": "vibe_coding",
        "prize_pool": "$10,000 Cash",
        "prize_usd": 10000,
        "prize_type": "cash",
        "prize_badge": "$10,000 Cash ($4K / $2.5K / $1.5K / $1K x 2)",
        "non_cash_perks": ["Works via Single MCP Endpoint", "Native Claude / Cursor Support"],
        "deadline_iso": "2027-01-18T18:29:59Z",
        "deadline_display": "Jan 18, 2027 (11:59 PM IST)",
        "url": "https://www.hackerearth.com/lp/challenges/contextcon",
        "eligibility": "Global & India Open (100% Online, Free)",
        "vibe_coder_score": "99% MCP Vibe Coder Fit",
        "brief": "Build AI agents with shared memory and decision traces connected via Meko's single MCP endpoint.",
        "recommended_stack": "Claude / Cursor + Meko Single MCP Endpoint + Next.js",
        "strategy": "Zero database ops needed: connect straight through their one-line MCP endpoint inside Cursor and demo shared agent memory.",
        "tags": ["HackerEarth", "MCP", "Vibe Coding"],
    },
    {
        "id": "devpost_twilio_voice_ai",
        "title": "Twilio Voice AI Hackathon",
        "organizer": "Twilio",
        "platform": "Devpost / Twilio",
        "track": "vibe_coding",
        "prize_pool": "$30,000 Cash",
        "prize_usd": 30000,
        "prize_type": "cash",
        "prize_badge": "$30,000 Cash ($7.5K x 2 + $3K x 2 + 6x $1.5K)",
        "non_cash_perks": ["10 Cash Winners Total", "Fits Your Twilio + Claude Experience", "Voice-First NPC Track Included"],
        "deadline_iso": "2027-01-26T01:00:00Z",
        "deadline_display": "Jan 26, 2027 (06:30 AM IST)",
        "url": "https://twilio.devpost.com/",
        "eligibility": "Global & India Open (100% Online, Free)",
        "vibe_coder_score": "99% Tailored Match (Previous Twilio Build)",
        "brief": "Build a real-time conversational Voice AI agent or voice-first interactive NPC character that answers live phone calls.",
        "recommended_stack": "Cursor + Twilio ConversationRelay + OpenAI/Gemini Realtime + Next.js",
        "strategy": "Huge unfair advantage given your previous SlotSaver Twilio voice build. Track 2 (Voice-First NPC) is super creative and storytelling-heavy.",
        "tags": ["Twilio", "Voice AI", "Vibe Coding"],
    },
    {
        "id": "nexmuse_ai_music_2027",
        "title": "NEXMUSE 2027 AI Music Video & Character Contest",
        "organizer": "NEXMUSE",
        "platform": "NEXMUSE / AI Creative",
        "track": "design_creative",
        "prize_pool": "$15,000 (KRW 21M Cash)",
        "prize_usd": 15000,
        "prize_type": "cash",
        "prize_badge": "KRW 21,000,000 (~$15K) Cash + Character Design Brief",
        "non_cash_perks": ["Zero Coding (Visual Styling + AI Music Video)", "Separate Student & Adult Divisions", "Free Worldwide Entry"],
        "deadline_iso": "2027-01-31T14:59:59Z",
        "deadline_display": "Jan 31, 2027 (08:29 PM IST)",
        "url": "https://nexmuse.kr/",
        "eligibility": "Global & India Open (100% Online, Free)",
        "vibe_coder_score": "100% Character Design & Music Fit",
        "brief": "Pick one of 24 MUSE AI virtual performers, design their visual debut style, generate an original song, and produce a finished music video.",
        "recommended_stack": "Suno/Udio + Visual Character Design + AI Video Editor",
        "strategy": "Combines art direction, character branding, and YouTube audience engagement into one zero-code creative challenge.",
        "tags": ["Character Design", "AI Music Video", "No Code"],
    },
    {
        "id": "tripo3d_gamejam_2027",
        "title": "Tripothon S1.5 Game Jam: Chapter Zero",
        "organizer": "Tripo AI",
        "platform": "Tripo AI / Games",
        "track": "games",
        "prize_pool": "$74,200 Cash + GDC Showcase",
        "prize_usd": 74200,
        "prize_type": "cash",
        "prize_badge": "Up to $74,200 Cash (35+ Paid Winners + GDC 2027 Showcase)",
        "non_cash_perks": ["Best Solo ($2K), Best First Game ($1K), 20x $1K Merit", "GDC 2027 Publisher Showcase Opportunity", "AI 3D Asset Generation Included"],
        "deadline_iso": "2027-01-31T23:59:59Z",
        "deadline_display": "Feb 1, 2027 (05:29 AM IST)",
        "url": "https://studio.tripo3d.ai/event/gamejam-2027",
        "eligibility": "Global & India Open (100% Online, Free, Solo OK)",
        "vibe_coder_score": "99% Vibe-Coded Browser Game Fit",
        "brief": "Build a 3-to-5-minute playable 'Chapter Zero' game opening or interactive story using Tripo AI 3D assets across 4 tracks.",
        "recommended_stack": "Cursor + Three.js / WebGL + Tripo AI 3D Models + ElevenLabs",
        "strategy": "Over 35 cash awards including Best Solo ($2K), Best First Game ($1K), and Best AI-Native Gameplay ($1K) make ROI super strong.",
        "tags": ["AI Games", "$74K Cash", "Tripo AI", "GDC Showcase"],
    },
    {
        "id": "starfield_ultimate_ai_game",
        "title": "Ultimate AI Game Hackathon",
        "organizer": "Starfield Labs (formerly lablab.ai)",
        "platform": "Starfield Labs",
        "track": "games",
        "prize_pool": "PS5 Pro + GTA VI Per Member",
        "prize_usd": 6000,
        "prize_type": "gadgets",
        "prize_badge": "PS5 Pro + GTA VI For Every Winning Team Member",
        "non_cash_perks": ["PS5 Pro Console + GTA VI Each Member", "No Coding Required AI Game"],
        "deadline_iso": "2027-01-31T23:59:59Z",
        "deadline_display": "Feb 1, 2027 (05:29 AM IST)",
        "url": "https://starfieldlabs.ai/ai-hackathons/ultimate-ai-game-hackathon",
        "eligibility": "Global & India Open (100% Online, Free)",
        "vibe_coder_score": "100% AI Game Vibe Fit",
        "brief": "Create the ultimate AI-powered game in browser/web format. Winning team wins a PS5 Pro + GTA VI for every member.",
        "recommended_stack": "Cursor + Three.js / Phaser + AI NPC Dialogue Engine",
        "strategy": "Combine dynamic AI villain memory + crisp stylized visuals (can even reuse mechanics across Tripo Game Jam!).",
        "tags": ["PS5 Pro", "AI Games", "Hardware", "No Code"],
    },
    {
        "id": "google_cloud_agents_impact",
        "title": "Google Cloud: Agents for Impact Digital Hackathon",
        "organizer": "Google Cloud",
        "platform": "Google Cloud",
        "track": "vibe_coding",
        "prize_pool": "Cash + Cloud Next '27 Stage",
        "prize_usd": 10000,
        "prize_type": "fast_track",
        "prize_badge": "Cash Prizes + Present Onstage at Google Cloud Next '27",
        "non_cash_perks": ["35 Free Monthly Google Cloud Credits", "Verified Google Cloud Agent Badge", "Onstage Google Cloud Next '27 Slot"],
        "deadline_iso": "2027-01-31T23:59:59Z",
        "deadline_display": "Jan 2027 (Digital Arena Jan 21 + Self-Paced Build)",
        "url": "https://cloud.google.com/resources/offers-agents-for-impact-digital-hackathon",
        "eligibility": "Global & India Open (100% Online, Free)",
        "vibe_coder_score": "99% Gemini + ADK Vibe Fit",
        "brief": "Build and deploy a social-impact AI agent (public health, food equity, civic/emergency tools) using Google Agent Development Kit (ADK) and Gemini.",
        "recommended_stack": "Cursor + Google ADK + Gemini API + Cloud Run Free Tier",
        "strategy": "Prestige Google Cloud credential + self-paced January timeline. Pair a clear India civic/health problem with a live Gemini ADK agent.",
        "tags": ["Google Cloud", "Gemini", "Cloud Next '27", "Vibe Coding"],
    },
    {
        "id": "unstop_beyond_limits_2027",
        "title": "Beyond Limits 2027",
        "organizer": "beunwrapd",
        "platform": "Unstop",
        "track": "product_pitch",
        "prize_pool": "$5,300 (INR 4.5L Cash)",
        "prize_usd": 5300,
        "prize_type": "cash",
        "prize_badge": "INR 4,50,000 Cash Pool",
        "non_cash_perks": ["100% Online Global", "Open Product & Design Innovation"],
        "deadline_iso": "2027-02-01T18:29:59Z",
        "deadline_display": "Feb 1, 2027 (11:59 PM IST)",
        "url": "https://unstop.com/hackathons/beyond-limits-2027-beunwrapd-1844080",
        "eligibility": "Global & India Open (100% Online, Free)",
        "vibe_coder_score": "97% Product & Vibe Fit",
        "brief": "Global online product and technology innovation hackathon focused on creative high-impact solutions.",
        "recommended_stack": "Next.js + Claude/Gemini API + Supabase + Product Video",
        "strategy": "Focus on problem clarity, consumer adoption, and live interactive product flow.",
        "tags": ["Unstop", "Product Pitch", "Online"],
    },
    {
        "id": "devpost_pico_space_program",
        "title": "Build with AI: PICO Space Program",
        "organizer": "PICO (ByteDance)",
        "platform": "Devpost / ByteDance",
        "track": "games",
        "prize_pool": "$51K Cash + $100K Claude + Mac Mini",
        "prize_usd": 151000,
        "prize_type": "gadgets",
        "prize_badge": "$51K Cash + $100K Claude/Tripo Credits + Mac Mini + US Trip",
        "non_cash_perks": ["32 Cash Prizes ($10K Top)", "$100,000 Claude, Tripo & Visko Credits + Mac Mini", "Paid San Jose Finalist Travel", "NO HEADSET NEEDED (Emulator Only)"],
        "deadline_iso": "2027-02-01T22:00:00Z",
        "deadline_display": "Feb 2, 2027 (03:30 AM IST)",
        "url": "https://pico-space-program.devpost.com/",
        "eligibility": "Global & India Open (Online, Free, No Headset)",
        "vibe_coder_score": "97% AI-Agent Spatial Design Fit",
        "brief": "Design spatial apps or games using frontier AI coding agents and the PICO emulator (headset not required). 32 cash winners plus Mac Mini & Claude credits.",
        "recommended_stack": "Claude Code / Cursor + PICO CLI / WebSpatial",
        "strategy": "WebSpatial interactive dashboard or spatial mini-game with Claude Code + PICO emulator lets you compete for 32 prizes + San Jose trip with zero VR hardware.",
        "tags": ["Claude Credits", "Mac Mini", "Spatial Design", "No Headset"],
    },
    {
        "id": "if_design_student_2027",
        "title": "iF Design Student Award 2027",
        "organizer": "iF International Forum Design",
        "platform": "iF Design",
        "track": "design_creative",
        "prize_pool": "$53,000 (EUR 50,000 Cash)",
        "prize_usd": 53000,
        "prize_type": "cash",
        "prize_badge": "EUR 50,000 (~$53K) Prize Fund + NYC Awards Ceremony (FREE!)",
        "non_cash_perks": ["World's Most Prestigious Student Design Award", "100% Free to Enter (Zero Coding Needed)", "NYC Ceremony June 2027 + Global Portfolio Stamp"],
        "deadline_iso": "2027-02-03T22:59:59Z",
        "deadline_display": "Feb 4, 2027 (04:29 AM IST)",
        "url": "https://ifdesign.com/en/if-design-student-award",
        "eligibility": "Global & India University Students (100% Online, Free, Solo or 1-4)",
        "vibe_coder_score": "100% Pure Product & UI Design Fit",
        "brief": "Design a bold product, digital UX, service, or social-impact concept aligned with one of the 15 UN SDGs. Pure design presentation boards + concept storytelling.",
        "recommended_stack": "Figma + AI Concept Visuals + Clean Editorial Case Study Deck",
        "strategy": "PURE DESIGN POWERHOUSE: Zero code required, free entry, EUR 50,000 prize fund, and an iF Design Award on your resume immediately puts you in the top 1% of product/design applicants.",
        "tags": ["Product Design", "UI/UX Design", "EUR 50K", "No Code"],
    },
    {
        "id": "devpost_hacktitan_iwu",
        "title": "HackTitan",
        "organizer": "IWU / State Farm",
        "platform": "Devpost",
        "track": "vibe_coding",
        "prize_pool": "$10,000 Cash",
        "prize_usd": 10000,
        "prize_type": "cash",
        "prize_badge": "$10,000 Pure Cash ($5K x 2 State Farm Tracks)",
        "non_cash_perks": ["Students Only (Professionals Excluded)", "Global Student Eligibility"],
        "deadline_iso": "2027-02-04T22:00:00Z",
        "deadline_display": "Feb 5, 2027 (03:30 AM IST)",
        "url": "https://hacktitan.devpost.com/",
        "eligibility": "College Students Only Worldwide & India (Free)",
        "vibe_coder_score": "99% Student Vibe Coder Fit",
        "brief": "Online student-only hackathon sponsored by State Farm awarding two $5,000 cash prizes for consumer/insurtech web solutions.",
        "recommended_stack": "Next.js + Tailwind + AI Claims/Home-Safety Assistant",
        "strategy": "Student-only eligibility removes corporate teams; tailor your UI cleanly around State Farm insurance/home safety.",
        "tags": ["Student Only", "Vibe Coding", "Devpost"],
    },
    {
        "id": "clickhouse_good_work_2027",
        "title": "Good Work Hackathon (ClickHouse x AWS x Langfuse)",
        "organizer": "ClickHouse x AWS x Langfuse",
        "platform": "ClickHouse / AWS",
        "track": "product_pitch",
        "prize_pool": "$9K+ Per Region + AWS Summit Trip",
        "prize_usd": 27000,
        "prize_type": "fast_track",
        "prize_badge": "Paid AWS Summit Trip or $5K + $2.5K + $1.5K Per Region",
        "non_cash_perks": ["Free AWS Credits for Approved Participants", "Paid Trip to Present at AWS Summit", "Dev Tools Banned (Real-World Human Apps Only!)"],
        "deadline_iso": "2027-02-06T11:59:59Z",
        "deadline_display": "Feb 6, 2027 (05:29 PM IST; Kickoff Jan 4)",
        "url": "https://globalhackathon.clickhouse.com/",
        "eligibility": "Global & India Open (100% Online, Free, Solo OK)",
        "vibe_coder_score": "98% Product-First Vibe Fit",
        "brief": "Build a practical AI product for real people outside tech (teachers, nurses, farmers, small businesses, civic staff) using ClickHouse, AWS, Langfuse, and any LLM.",
        "recommended_stack": "Cursor + Next.js + ClickHouse Cloud Free + Langfuse + AWS Credits",
        "strategy": "Developer tools and generic chatbots are banned! Your product-thinking edge shines here: pick one specific non-tech persona.",
        "tags": ["Product", "AWS Summit Trip", "Vibe Coding"],
    },
    {
        "id": "bloom_ai_film_2027",
        "title": "BLOOM AI Film Contest 2027",
        "organizer": "LightKing",
        "platform": "BLOOM / AI Creative",
        "track": "design_creative",
        "prize_pool": "$6,500 (JPY 1,000,000 Cash)",
        "prize_usd": 6500,
        "prize_type": "cash",
        "prize_badge": "JPY 1,000,000 Cash (2x 300K Grand Prix + 5x 80K Jury)",
        "non_cash_perks": ["Any AI Video Tools Accepted", "7 Paid Cash Winners", "Reuse Any Non-Winning Original AI Short"],
        "deadline_iso": "2027-02-08T14:59:59Z",
        "deadline_display": "Feb 8, 2027 (08:29 PM IST)",
        "url": "https://bloom-aicontest.com/guidelines",
        "eligibility": "Global & India Open (100% Online, Free)",
        "vibe_coder_score": "100% No-Code AI Creative Fit",
        "brief": "Submit a 1-to-3-minute AI live-action or animated film in any genre made with any AI tools. Open globally to all nationalities.",
        "recommended_stack": "Any AI Video/Audio Stack + Strong Narrative",
        "strategy": "Zero coding needed and accepts existing non-winning AI shorts, so you can cross-submit your January Chroma/Flick film.",
        "tags": ["AI Film", "Design & Creative", "No Code"],
    },
    {
        "id": "devpost_developerweek_2027",
        "title": "DeveloperWeek 2027 Hackathon",
        "organizer": "DevNetwork",
        "platform": "Devpost",
        "track": "vibe_coding",
        "prize_pool": "$5,000+ Cash + $12.5K Value",
        "prize_usd": 12500,
        "prize_type": "cash",
        "prize_badge": "$5K+ Sponsor Cash + $12.5K Overall Winner Package",
        "non_cash_perks": ["Dedicated Global Online Track", "Enterprise Sponsor API Tracks"],
        "deadline_iso": "2027-02-11T22:00:00Z",
        "deadline_display": "Feb 12, 2027 (03:30 AM IST)",
        "url": "https://developerweek-2027-hackathon.devpost.com/",
        "eligibility": "Global & India Open (Online Track Free)",
        "vibe_coder_score": "98% Vibe Coder Fit",
        "brief": "Global online challenge hackathon alongside DeveloperWeek 2027 featuring multiple sponsor API challenges.",
        "recommended_stack": "Cursor + Next.js + Sponsor API + Fast Demo Video",
        "strategy": "Inspect which sponsor challenge has the fewest Devpost entries 48 hours before deadline and stack 1-2 compatible tracks.",
        "tags": ["DevNetwork", "Devpost", "Vibe Coding"],
    },
    {
        "id": "adc_capcut_ai_film_2027",
        "title": "ADC 106th Awards x CapCut AI Filmmaking Competition",
        "organizer": "The One Club (ADC) x CapCut",
        "platform": "ADC / CapCut Creative",
        "track": "design_creative",
        "prize_pool": "$36,000 Prizes + ADC Cube",
        "prize_usd": 36000,
        "prize_type": "cash",
        "prize_badge": "$36,000 Prizes + Legendary ADC Annual Award (100% FREE!)",
        "non_cash_perks": ["100% Free Entry Category (Normally Paid ADC Award)", "Solo Creator Acting as Full Studio", "Major Creative & Advertising Industry Prestige"],
        "deadline_iso": "2027-02-12T23:59:59Z",
        "deadline_display": "Feb 13, 2027 (Regular Jan 22; Extended Feb 12)",
        "url": "https://adcawards.org/ai-filmmaking-capcut-ai/",
        "eligibility": "Global & India Solo Creators (100% Online, Free)",
        "vibe_coder_score": "100% Creative Direction & Film Fit",
        "brief": "Prestigious Art Directors Club (ADC) 106th Annual Awards free category with CapCut AI: direct a cinematic solo short film with big-screen storytelling craft.",
        "recommended_stack": "CapCut AI + ElevenLabs + Creative Direction",
        "strategy": "ADC Awards carry huge prestige in design, advertising, and creative tech agencies, and this CapCut AI track is completely free to enter.",
        "tags": ["ADC Awards", "Design & Creative", "$36K Prizes", "No Code"],
    },
    {
        "id": "edf_ai_vibecoding_2027",
        "title": "AI Vibecoding Hackathon 2027",
        "organizer": "Endangered Developers Foundation x Cohortea",
        "platform": "Internshala / Global",
        "track": "vibe_coding",
        "prize_pool": "$5,000 USD Cash",
        "prize_usd": 5000,
        "prize_type": "cash",
        "prize_badge": "$5,000 USD Cash (100% Dedicated to Vibe Coding)",
        "non_cash_perks": ["Explicitly Judged on AI-Assisted Vibe Coding", "4-Day Online Global Sprint"],
        "deadline_iso": "2027-02-21T18:29:59Z",
        "deadline_display": "Feb 21, 2027 (11:59 PM IST)",
        "url": "https://internshala.com/competitions/ai-vibecoding-hackathon/",
        "eligibility": "Global & India Open (100% Online, Free)",
        "vibe_coder_score": "100% Pure Vibe Coding Fit",
        "brief": "Four-day global online hackathon explicitly designed for builders using AI coding tools (Cursor, Claude, Lovable, Bolt) to ship functional real-world apps.",
        "recommended_stack": "Cursor / Claude Code + Next.js + Supabase + Vercel",
        "strategy": "Built specifically for your workflow: judges score practical problem solving, UI polish, and how effectively you leverage AI tools.",
        "tags": ["Vibe Coding", "$5K Cash", "Global Online"],
    },
    {
        "id": "hacknation_8_global",
        "title": "Hack-Nation 8th Global AI Hackathon",
        "organizer": "Hack-Nation x HN12 Ventures",
        "platform": "AI Labs / Hack-Nation",
        "track": "product_pitch",
        "prize_pool": "$30K+ Cash/API + $200K+ Credits",
        "prize_usd": 30000,
        "prize_type": "fast_track",
        "prize_badge": "$30K+ Cash/API + OpenAI & Databricks Recruiting",
        "non_cash_perks": ["OpenAI, Databricks & HRT Recruiting (HackTalents)", "$200K+ AI Tool Credits", "HN12 Ventures Seed Track (4 YC Alumni Teams)"],
        "deadline_iso": "2027-02-27T14:00:00Z",
        "deadline_display": "Feb 27-28, 2027 (Rolling Batch Applications Open Now)",
        "url": "https://hack-nation.ai/",
        "eligibility": "Global & India Online Participation Open (Free)",
        "vibe_coder_score": "100% Vibe Coder + Founder Fit",
        "brief": "24-hour global AI sprint judged by OpenAI, Meta & Apple engineers. Challenges drop at kickoff; top teams enter HN12 Ventures or HackTalents hiring.",
        "recommended_stack": "Cursor / Claude Code + Free Sponsor Credits + Next.js",
        "strategy": "Apply early because applications review in rolling batches. Dual path: venture check OR direct recruiting bypass into OpenAI/Databricks.",
        "tags": ["YC Alumni", "Product Pitch", "Recruiting Fast-Track"],
    },
    {
        "id": "hackernoon_decentralize_ai_r2",
        "title": "Decentralize AI Hackathon (Round 2)",
        "organizer": "HackerNoon x Nosana",
        "platform": "HackerNoon",
        "track": "product_pitch",
        "prize_pool": "$51,750+ Cash + $35K Compute",
        "prize_usd": 51750,
        "prize_type": "ai_subs",
        "prize_badge": "$51,750+ Cash + $35K Credits ($70 Instant Nosana)",
        "non_cash_perks": ["$70 Instant Nosana Credits (First 500)", "Blog Post & Architecture Concept Essays Accepted", "Multiple Submissions Allowed"],
        "deadline_iso": "2027-02-27T23:59:59Z",
        "deadline_display": "Feb 27, 2027 (05:29 AM IST Feb 28)",
        "url": "https://decentralizeai.tech/",
        "eligibility": "Global & India Open (100% Online, Free)",
        "vibe_coder_score": "99% Writing & Concept Fit",
        "brief": "Publish product/architecture essays & decentralized AI demos on HackerNoon (Round 2: Dec 2026-Mar 2027). Concept-stage essays qualify directly.",
        "recommended_stack": "Editorial Writing + Clean Diagrams + Optional Vibe Demo",
        "strategy": "Readership and clear storytelling win here! Publish multiple crisp pieces across Round 2.",
        "tags": ["Writing", "HackerNoon", "No Code OK"],
    },
    {
        "id": "apple_swift_student_2027",
        "title": "Apple Swift Student Challenge 2027",
        "organizer": "Apple",
        "platform": "Apple Developer",
        "track": "design_creative",
        "prize_pool": "WWDC Cupertino Trip + Apple Gear",
        "prize_usd": 8000,
        "prize_type": "fast_track",
        "prize_badge": "All-Expenses WWDC Trip (Distinguished) + Apple Gear + Dev Program",
        "non_cash_perks": ["Distinguished Winners Invited to Apple Park Cupertino (WWDC)", "Apple Developer Program Membership + Exclusive Apple Gear", "Judged Heavily on Design & Storytelling"],
        "deadline_iso": "2027-02-28T23:59:59Z",
        "deadline_display": "Feb 28, 2027 (Submissions Open Feb 8-28)",
        "url": "https://developer.apple.com/swift-student-challenge/",
        "eligibility": "Global & India College Students (100% Online, Free)",
        "vibe_coder_score": "95% Vibe-Coded SwiftUI Design Fit",
        "brief": "Create an interactive 3-minute Swift Playground app experience on macOS/iOS showcasing creativity, design craft, accessibility, and storytelling.",
        "recommended_stack": "Your MacBook + Swift Playgrounds + Claude/Cursor SwiftUI",
        "strategy": "You already have a MacBook! Claude writes clean SwiftUI Playgrounds effortlessly, and Apple judges prioritize interactive design taste and storytelling.",
        "tags": ["Apple", "UI/UX Design", "WWDC Trip", "Student Only"],
    },
    {
        "id": "hult_prize_2027",
        "title": "Hult Prize 2027 Global Student Startup Competition",
        "organizer": "Hult Prize Foundation",
        "platform": "Hult Prize / Global",
        "track": "product_pitch",
        "prize_pool": "$1,000,000 Startup Prize",
        "prize_usd": 1000000,
        "prize_type": "fast_track",
        "prize_badge": "$1,000,000 Grand Prize + Global Accelerator (Zero Code!)",
        "non_cash_perks": ["World's Largest Student Pitch Competition", "Zero Coding Required (Pure Business & Product Pitch)", "Open to All Undergrad Degrees (Teams 2-4)"],
        "deadline_iso": "2027-02-28T23:59:59Z",
        "deadline_display": "Mar 1, 2027 (05:29 AM IST Open App Close)",
        "url": "https://www.hultprize.org/",
        "eligibility": "Global & India Undergrad Students 18+ (Teams 2-4, Free)",
        "vibe_coder_score": "100% Business & Product Pitch Fit",
        "brief": "Pitch a for-profit social-impact startup idea aligned with any UN SDG. Open to every college student globally via free Online Open Application.",
        "recommended_stack": "Business Model + Pitch Deck + Optional Vibe-Coded Landing Page",
        "strategy": "Literally built for IIM/BBA product & startup builders! Pair a sharp India-scale business thesis with a polished vibe-coded interactive prototype.",
        "tags": ["$1M Prize", "Product Pitch", "No Code", "Student Only"],
    },
    {
        "id": "eucnff_ai_cinema_2027",
        "title": "EU-China AI Cinema & Future Storytelling 2027",
        "organizer": "EU-China Film Festival",
        "platform": "EUCNFF / AI Creative",
        "track": "design_creative",
        "prize_pool": "$19,000 (EUR 18,000 Cash)",
        "prize_usd": 19000,
        "prize_type": "cash",
        "prize_badge": "18 x EUR 1,000 Cash Awards (9 Dedicated International Winners!)",
        "non_cash_perks": ["9 Separate International Winners (High Odds)", "Shorts, Microdramas, Animation & Digital Art", "Previously Released AI Works Accepted"],
        "deadline_iso": "2027-03-15T22:59:59Z",
        "deadline_display": "Mar 16, 2027 (04:29 AM IST)",
        "url": "https://www.eucnff.com/ai-cinema/call-for-entries-en/",
        "eligibility": "Global & India Open (100% Online, Free)",
        "vibe_coder_score": "100% No-Code AI Art & Film Fit",
        "brief": "Free international AI cinema and digital art call awarding 18 cash prizes of EUR 1,000 each (half strictly reserved for international non-China creators).",
        "recommended_stack": "Any AI Video / Animation / Digital Art Tools",
        "strategy": "Allows previously released AI shorts or digital art pieces, making it an easy extra submission for any AI film you produce this winter.",
        "tags": ["AI Film", "Digital Art", "EUR 18K", "No Code"],
    },
    {
        "id": "devpost_build_beyond_2027",
        "title": "Build Beyond Hackathon 2027",
        "organizer": "Build Beyond",
        "platform": "Devpost",
        "track": "vibe_coding",
        "prize_pool": "$5,000 Cash",
        "prize_usd": 5000,
        "prize_type": "cash",
        "prize_badge": "$5,000 Pure Cash Grand Prize",
        "non_cash_perks": ["No Specific Tech Lock-In", "Open Product & Design Execution"],
        "deadline_iso": "2027-03-15T22:00:00Z",
        "deadline_display": "Mar 16, 2027 (03:30 AM IST)",
        "url": "https://build-beyond.devpost.com/",
        "eligibility": "Global & India Open (100% Online, Free)",
        "vibe_coder_score": "100% Vibe Coder Fit",
        "brief": "Two-week March sprint focused on identifying a real human problem and launching a polished, usable AI or web solution (no prior specialization required).",
        "recommended_stack": "Next.js + Claude Code + Supabase + Clean UX",
        "strategy": "Ideal post-January sprint target. Emphasize real user traction and crisp walkthrough storytelling.",
        "tags": ["Open Theme", "Devpost", "Vibe Coding"],
    },
    {
        "id": "devpost_machine_age_2027",
        "title": "MACHINE AGE: 90-Day Global AI Challenge",
        "organizer": "Paramam",
        "platform": "Devpost",
        "track": "vibe_coding",
        "prize_pool": "$10,000+ Cash",
        "prize_usd": 10000,
        "prize_type": "cash",
        "prize_badge": "$10,000 Cash ($5K / $3K / $2K) + Expanding Partner Perks",
        "non_cash_perks": ["Open to Independent Builders & Founders", "Expanding Cloud & AI Credit Pool"],
        "deadline_iso": "2027-03-31T22:00:00Z",
        "deadline_display": "Apr 1, 2027 (03:30 AM IST)",
        "url": "https://machineage.devpost.com/",
        "eligibility": "Global & India Open (100% Online, Free)",
        "vibe_coder_score": "99% Vibe Coder Fit",
        "brief": "90-day global AI building competition (Jan 1 - Mar 31, 2027) rewarding bold shipped AI products and consumer tools.",
        "recommended_stack": "Cursor / Claude Code + Next.js + AI Stack",
        "strategy": "Long horizon lets you polish your best multi-week AI product instead of rushing a 48-hour prototype.",
        "tags": ["90-Day Sprint", "AI SaaS", "Vibe Coding"],
    },
    {
        "id": "devpost_devweek_ny_2027",
        "title": "DeveloperWeek New York 2027 Hackathon",
        "organizer": "DevNetwork",
        "platform": "Devpost",
        "track": "vibe_coding",
        "prize_pool": "$12,500 Value + Sponsor Cash",
        "prize_usd": 12500,
        "prize_type": "cash",
        "prize_badge": "$12,500 Overall Package + Enterprise Sponsor Tracks",
        "non_cash_perks": ["Dedicated Global Online Track (May 31 - Jun 17)", "Multiple Sponsor Challenges"],
        "deadline_iso": "2027-06-17T22:00:00Z",
        "deadline_display": "Jun 18, 2027 (03:30 AM IST)",
        "url": "https://developerweek-new-york-2027.devpost.com/",
        "eligibility": "Global & India Open (Online Track Free)",
        "vibe_coder_score": "98% Vibe Coder Fit",
        "brief": "Global online challenge hackathon co-located with DeveloperWeek NY 2027 featuring enterprise API sponsor tracks.",
        "recommended_stack": "Cursor + Next.js + Sponsor APIs",
        "strategy": "Register early so you receive sponsor API tracks the moment they drop in May 2027.",
        "tags": ["DevNetwork", "Devpost", "Upcoming"],
    },
    {
        "id": "devpost_devnetwork_api_2027",
        "title": "DevNetwork API + Cloud + AI Hackathon 2027",
        "organizer": "DevNetwork",
        "platform": "Devpost",
        "track": "vibe_coding",
        "prize_pool": "$12,500 Cash + 5x Amazon Echo",
        "prize_usd": 12500,
        "prize_type": "gadgets",
        "prize_badge": "$12,500 Cash Overall + Up to 5 Amazon Echo Devices",
        "non_cash_perks": ["$12,500 Cash to Overall Winner", "Up to 5 Amazon Echo Devices + Conference Passes", "Global Online Build Aug 23 - Sep 10"],
        "deadline_iso": "2027-09-10T22:00:00Z",
        "deadline_display": "Sep 11, 2027 (03:30 AM IST)",
        "url": "https://devnetwork-api-hackathon-2027.devpost.com/",
        "eligibility": "Global & India Open 18+ (Online Track Free)",
        "vibe_coder_score": "99% Vibe Coder API Fit",
        "brief": "Global online API, Cloud, and AI hackathon alongside API World 2027 awarding $12,500 cash + hardware to the top build.",
        "recommended_stack": "Cursor + Next.js + Cloud & AI APIs",
        "strategy": "Bookmark and enter when the online window opens Aug 23, 2027.",
        "tags": ["DevNetwork", "Devpost", "Vibe Coding", "Hardware"],
    },
]

# Keywords that disqualify overly technical ML/systems/crypto/ineligible scraped entries
EXCLUDED_KEYWORDS = (
    "high school", "grades 9", "9-12", "k-12", "6-12", "qnx", "rtos", "real-time operating system",
    "apn partner", "aws partner", "partnerships re:imagined", "b.tech only", "btech only",
    "united states only", "u.s. only", "us residents only", "canada only", "europe only",
    "anywhere in europe", "latin america", "latam", "dropi", "pcb design", "easyeda",
    "jlcpcb", "marine energy", "hydropower", "arcticathon", "slay hacks",
    "imagine cup", "night shift", "rl-gym-dec-26",
    "frostbyte", "forgehacks", "checkpoint 1", "checkpoint x lineage", "arbiter hacks",
    "ai for human impact", "sunnyhacks", "hackstead", "students in ai", "techfiesta",
    "12 days of ai", "global fintech", "ovo hack", "syntax hacks", "united hacks",
    "galuxium", "propel pitchfest", "hero campus challenge", "build your bharat",
    "microbial consortia", "brain-computer interface", "br41n.io", "embodied ai",
    "singapore", "hong kong", "tsmc", "cerqa", "recerqa", "barcelona build",
    "protocol zero", "apex ctf", "lighthouse", "qiyuan", "shusheng", "ycma",
    "amap", "gaode", "gpf hackathon", "gs1 hong kong", "inceptrix", "incpetrix",
    "interloop", "odoo x jbit", "talentbank", "lkygbpc", "lee kuan yew",
    "winter hacks", "wemakedevs.org/aws/winter", "quantum circuit", "hireveinai",
    # Reject overly technical ML / systems / academic / crypto-infra benchmarks
    "kaggle.com/competitions", "kaggle.com/c/", "zindi.africa", "frontieror", "wsdm", "sglang",
    "bittensor", "stellar-hacks", "codegeist", "kernel", "cuda", "fpga", "verilog",
    "silicon", "operations research", "radio access network", "telcoretrieve",
    "methane", "physical-engineering", "generalistgaming", "lamport", "ctf",
    "capture the flag", "competitive programming", "smart contract audit",
)

FAKE_INFLATED_PATTERNS = (
    "momen", "codecrafters", "adaption credits", "deployxa credits", ".xyz domain", "arcticathon",
    "to be announced", "all sponsor credits",
)

CHINA_LOCAL_MARKERS = (
    "modelscope.cn", "tianchi.aliyun.com", "trae.cn", "huaweicloud.com", "ardot.tencent",
    "qixiangai.com", "primebot.com", "opencsg.com", "oshwhub.com", "quectel.com.cn",
    "developer-cn.picoxr", "moonbitlang.github.io", "xz.aliyun.com", "openatom.tech",
    "infinitensor.com", "lbsai.amap.com", "gasdc.gzdex.com.cn", "ycma-ai.com",
    "qupper.fastrun.com.cn",
)


def _http_get(url, timeout=12):
    ctx = ssl.create_default_context()
    ctx.check_hostname = False
    ctx.verify_mode = ssl.CERT_NONE
    req = urllib.request.Request(
        url,
        headers={"User-Agent": "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36"},
    )
    with urllib.request.urlopen(req, context=ctx, timeout=timeout) as resp:
        return resp.read().decode("utf-8", errors="ignore")


def get_slug_key(url: str) -> str:
    if not url:
        return ""
    u = re.sub(r"^https?://(www\.)?", "", url.strip().lower()).rstrip("/")
    if ".devpost.com" in u:
        return "dp:" + u.split(".devpost.com")[0]
    if "unstop.com/" in u:
        m = re.search(r"-(\d+)(?:\?|$)", u)
        if m:
            return "unstop:" + m.group(1)
    if "grayswan.ai/arena/challenge/" in u:
        return "gs:" + u.split("challenge/")[-1].split("?")[0]
    if "dorahacks.io/hackathon/" in u:
        return "dh:" + u.split("hackathon/")[-1].split("/")[0]
    if "worldwideagenticweb.org" in u:
        return "dp:cognizant-agenticweb"
    if "luma.com/9j6zoc6n" in u or "hack-nation.ai" in u:
        return "hn:hacknation8"
    if "competehub.dev/en/competitions/lumaa06a9bd6ff089bf4b7684cfe68229e28" in u or "globalhackathon.clickhouse.com" in u:
        return "ch:goodwork2027"
    return u.split("?")[0]


def _parse_deadline_iso(raw_date: str):
    if not raw_date:
        return None
    s = str(raw_date).strip()
    try:
        dt = datetime.fromisoformat(s.replace("Z", "+00:00"))
        if dt.tzinfo is None:
            dt = dt.replace(tzinfo=timezone.utc)
        return dt.astimezone(timezone.utc)
    except Exception:
        pass
    if re.match(r"^\d{4}-\d{2}-\d{2}$", s):
        return datetime.fromisoformat(s + "T23:59:59+00:00")
    return None


def _is_active(deadline_iso: str, min_hours: int = MIN_HOURS_REMAINING) -> bool:
    dt = _parse_deadline_iso(deadline_iso)
    if not dt:
        return False
    cutoff = datetime.now(timezone.utc) + timedelta(hours=min_hours)
    return dt > cutoff


def _has_real_reward(text_lower: str, numeric_usd: int) -> bool:
    gadget_or_sub = any(
        w in text_lower
        for w in (
            "macbook", "mac mini", "mac studio", "iphone", "vision pro", "ps5",
            "seeker", "rtx", "radeon", "dgx", "claude", "anthropic", "cursor",
            "openai", "chatgpt", "mwc", "wwdc", "fast-track", "pre-placement", "ppi"
        )
    )
    if gadget_or_sub and numeric_usd >= 1000:
        return True
    if numeric_usd >= 5000 and not any(fp in text_lower for fp in FAKE_INFLATED_PATTERNS):
        return True
    return False


def _infer_track(blob: str) -> str:
    if any(k in blob for k in ("design", "figma", "framer", "webflow", "rive", "film", "video", "music", "cinema", "art", "creative", "capcut", "adobe", "photoshop")):
        return "design_creative"
    if any(k in blob for k in ("game", "jam", "itch.io", "sandbox", "run.world", "esports", "spatial")):
        return "games"
    if any(k in blob for k in ("red team", "prompt injection", "jailbreak", "adversarial", "lockdown")):
        return "prompting"
    if any(k in blob for k in ("pitch", "gtm", "marketing", "startup", "business", "essay", "writing", "case study")):
        return "product_pitch"
    return "vibe_coding"


def fetch_devpost_hackathons(min_prize=5000, max_pages=8):
    """Scrape live open + upcoming online Devpost hackathons (filtered for non-ML / vibe-codable fit)."""
    harvested = []
    seen = set()
    cutoff_utc = datetime.now(timezone.utc) + timedelta(hours=MIN_HOURS_REMAINING)

    for status in ("open", "upcoming"):
        for page in range(1, max_pages + 1):
            api_url = f"https://devpost.com/api/hackathons?challenge_type[]=online&status[]={status}&page={page}"
            try:
                data = json.loads(_http_get(api_url, timeout=12))
                items = data.get("hackathons", [])
                if not items:
                    break

                for h in items:
                    url = h.get("url", "")
                    if not url or url in seen:
                        continue
                    seen.add(url)

                    title = h.get("title", "").strip()
                    org = h.get("organization_name", "").strip() or "Devpost Partner"
                    prize_html = h.get("prize_amount", "")
                    clean_prize = re.sub(r"<[^>]+>", "", str(prize_html)).strip()

                    nums = re.findall(r"[\d,]+", clean_prize.replace(",", ""))
                    prize_val = int(nums[0]) if nums else 0
                    blob = f"{title} {org} {clean_prize} {url}".lower()

                    if "₹" in clean_prize and prize_val < 400000:
                        continue
                    if "₹" in clean_prize and prize_val >= 400000:
                        prize_val = int(prize_val / 85)

                    if any(bad in blob for bad in EXCLUDED_KEYWORDS):
                        continue
                    if not _has_real_reward(blob, prize_val):
                        continue

                    open_state = (h.get("open_state") or "").lower()
                    if open_state in ("closed", "ended"):
                        continue

                    dates_str = h.get("submission_period_dates", "")
                    deadline_iso = None
                    m = re.search(r"-\s*([A-Za-z]+\s+\d+,\s+\d{4})$", dates_str)
                    if not m:
                        m = re.search(r"([A-Za-z]+\s+\d+,\s+\d{4})$", dates_str)
                    if m:
                        try:
                            dt_end = datetime.strptime(m.group(1), "%b %d, %Y").replace(
                                hour=22, minute=0, second=0, tzinfo=timezone.utc
                            )
                            if dt_end <= cutoff_utc:
                                continue
                            deadline_iso = dt_end.strftime("%Y-%m-%dT%H:%M:%SZ")
                        except Exception:
                            pass
                    else:
                        m2 = re.match(r"^([A-Za-z]+)\s+\d+\s*-\s*(\d+,\s*\d{4})$", dates_str.strip())
                        if m2:
                            try:
                                dt_end = datetime.strptime(f"{m2.group(1)} {m2.group(2)}", "%b %d, %Y").replace(
                                    hour=22, minute=0, second=0, tzinfo=timezone.utc
                                )
                                if dt_end <= cutoff_utc:
                                    continue
                                deadline_iso = dt_end.strftime("%Y-%m-%dT%H:%M:%SZ")
                            except Exception:
                                pass

                    if not deadline_iso:
                        continue

                    try:
                        page_html = subprocess.check_output(
                            ["curl", "-sL", "--max-time", "8", url],
                            text=True,
                            errors="ignore",
                        )
                        low_html = page_html.lower()
                        if any(bad in low_html for bad in ("high school students", "grades 9", "only open to high school")):
                            continue
                        if sum(1 for fp in FAKE_INFLATED_PATTERNS if fp in low_html) >= 1 and prize_val < 30000:
                            continue
                    except Exception:
                        pass

                    themes = [t.get("name", "") for t in h.get("themes", []) if t.get("name")]
                    harvested.append({
                        "id": f"dp_{h.get('id', abs(hash(url)) % 100000)}",
                        "title": title,
                        "organizer": org,
                        "platform": "Devpost",
                        "track": _infer_track(blob),
                        "prize_pool": clean_prize or f"${prize_val:,}",
                        "prize_usd": prize_val,
                        "prize_type": "gadgets" if any(g in blob for g in ("mac", "iphone", "gpu", "hardware", "dgx")) else ("ai_subs" if any(a in blob for a in ("credit", "claude", "openai", "cursor")) else "cash"),
                        "prize_badge": f"{clean_prize} Live Prize Pool",
                        "non_cash_perks": themes[:3] or ["Global Online Track", "Devpost Verified"],
                        "deadline_iso": deadline_iso,
                        "deadline_display": dates_str or "Check Official Page",
                        "url": url,
                        "eligibility": "Global Online (Check Country Rules)",
                        "vibe_coder_score": "92% Vibe Coder Fit (Devpost)",
                        "brief": f"{title} hosted by {org}. Themes: {', '.join(themes) if themes else 'AI & Product Innovation'}.",
                        "recommended_stack": "Cursor / Claude Code + Next.js + Sponsor API",
                        "strategy": "Verify official /rules tab before starting, then ship a working UI + crisp 60-second demo.",
                        "tags": (themes[:2] if themes else ["AI", "Online"]) + ["Devpost Live"],
                    })
            except Exception as e:
                print(f"[!] Devpost page {status} p{page} warning: {e}")
                break
    return harvested


def fetch_yatslist_hackathons(cutoff_utc: datetime):
    """Fetch open worldwide online hackathons from YatsList public JSON feed (excluding heavy ML/infra)."""
    harvested = []
    try:
        raw = _http_get("https://yatslist.com/hackathons.json", timeout=15)
        data = json.loads(raw)
        items = data.get("hackathons", []) if isinstance(data, dict) else data
        for item in items:
            fmt = str(item.get("format") or item.get("mode") or "").lower()
            if fmt not in ("线上", "online", "virtual", "remote"):
                continue

            url = (item.get("url") or item.get("link") or "").strip()
            if not url or any(cm in url.lower() for cm in CHINA_LOCAL_MARKERS):
                continue
            if "herox.com" in url.lower():
                continue

            deadline_raw = item.get("deadline") or item.get("end") or item.get("end_date") or ""
            dt_end = _parse_deadline_iso(deadline_raw)
            if not dt_end or dt_end <= cutoff_utc:
                continue

            title = (item.get("title_en") or item.get("title") or item.get("name") or "").strip()
            prize_str = (item.get("prize_en") or item.get("prize") or item.get("prize_summary") or "").strip()
            desc = (item.get("summary_en") or item.get("summary") or "").strip()
            blob = f"{title} {prize_str} {desc} {url}".lower()

            if any(bad in blob for bad in EXCLUDED_KEYWORDS):
                continue
            if any(cjk for cjk in title if "\u4e00" <= cjk <= "\u9fff"):
                continue
            if "no cash" in prize_str.lower() and not any(g in blob for g in ("mac", "iphone", "ps5", "gpu", "dgx", "wwdc", "mwc")):
                continue

            prize_usd = 0
            m_usd = re.search(r"(?:usd|\$|usdt|usdc)\s*([\d,]+)(?:\s*(k|m))?", blob)
            m_eur = re.search(r"(?:eur|€)\s*([\d,]+)(?:\s*(k))?", blob)
            m_inr = re.search(r"(?:inr|₹)\s*([\d,]+)", blob)
            if m_usd:
                val = int(m_usd.group(1).replace(",", ""))
                if m_usd.group(2) == "k":
                    val *= 1000
                elif m_usd.group(2) == "m":
                    val *= 1000000
                prize_usd = val
            elif m_eur:
                val = int(m_eur.group(1).replace(",", ""))
                if m_eur.group(2) == "k":
                    val *= 1000
                prize_usd = int(val * 1.06)
            elif m_inr:
                val = int(m_inr.group(1).replace(",", ""))
                prize_usd = int(val / 85)

            if not _has_real_reward(blob, prize_usd):
                continue

            title = title.replace("\u2014", "-").replace("\u2013", "-")
            prize_str = prize_str.replace("\u2014", "-").replace("\u2013", "-")
            desc = desc.replace("\u2014", "-").replace("\u2013", "-")

            harvested.append({
                "id": f"yl_{item.get('id') or abs(hash(url)) % 1000000}",
                "title": title[:110],
                "organizer": item.get("source") or "Verified Global Host",
                "platform": "Global Hub (YatsList)",
                "track": _infer_track(blob),
                "prize_pool": (prize_str[:46] + "...") if len(prize_str) > 48 else (prize_str or f"${prize_usd:,}"),
                "prize_usd": prize_usd,
                "prize_type": "gadgets" if any(g in blob for g in ("mac", "iphone", "ps5", "gpu", "seeker", "vision pro", "dgx")) else ("ai_subs" if any(a in blob for a in ("claude", "cursor", "credits", "api plan")) else "cash"),
                "prize_badge": prize_str[:90] or f"${prize_usd:,} Verified Pool",
                "non_cash_perks": ["Discovered via Global Aggregator", "100% Online Entry"],
                "deadline_iso": dt_end.strftime("%Y-%m-%dT%H:%M:%SZ"),
                "deadline_display": dt_end.strftime("%b %d, %Y"),
                "url": url,
                "eligibility": "Global Online (Verify Local Eligibility)",
                "vibe_coder_score": "92% Vibe & Creative Fit (Live)",
                "brief": desc[:260] or f"Live online competition: {title}.",
                "recommended_stack": "Cursor / Claude Code / No-Code Creative Tools",
                "strategy": "Check official page rules for exact track requirements and team limits, then build fast around a crisp demo.",
                "tags": ["Online", "Global", "Live Harvest"],
            })
    except Exception as e:
        print(f"[!] YatsList harvest warning: {e}")
    return harvested


def fetch_unstop_hackathons(cutoff_utc: datetime):
    """Fetch open free online high-prize hackathons & competitions from Unstop API."""
    harvested = []
    try:
        for opp in ("hackathons", "competitions"):
            for page in (1, 2):
                raw = _http_get(
                    f"https://unstop.com/api/public/opportunity/search-result?opportunity={opp}&per_page=30&oppstatus=open&page={page}",
                    timeout=15,
                )
                items = json.loads(raw).get("data", {}).get("data", [])
                for it in items:
                    if (it.get("region") or "").lower() != "online":
                        continue
                    url = f"https://unstop.com/{it.get('public_url', '')}".rstrip("/")
                    title = (it.get("title") or "").strip().replace("\u2014", "-").replace("\u2013", "-")
                    end_str = (it.get("regnRequirements") or {}).get("end_regn_dt") or ""
                    dt_end = _parse_deadline_iso(end_str)
                    if not dt_end or dt_end <= cutoff_utc:
                        continue

                    total_cash = 0
                    perks = []
                    for p in it.get("prizes", []):
                        if p.get("prize_type") == "kind":
                            continue
                        c = int(p.get("cash") or 0)
                        cur = (p.get("currencyCode") or "INR").upper()
                        if cur == "USD":
                            total_cash += c
                        elif cur == "INR":
                            total_cash += int(c / 85)
                        if p.get("pre_placement_interview") or p.get("pre_placement_opportunity"):
                            perks.append("Pre-Placement Interview (PPI)")

                    blob = f"{title} {url}".lower()
                    if any(bad in blob for bad in EXCLUDED_KEYWORDS):
                        continue
                    if total_cash < 4800:
                        continue

                    harvested.append({
                        "id": f"unstop_{it.get('id')}",
                        "title": title,
                        "organizer": (it.get("organisation") or {}).get("name") or "Unstop Partner",
                        "platform": "Unstop",
                        "track": _infer_track(blob),
                        "prize_pool": f"${total_cash:,} Est. Pool",
                        "prize_usd": total_cash,
                        "prize_type": "fast_track" if perks else "cash",
                        "prize_badge": f"${total_cash:,} Prize Pool" + (" + PPI" if perks else ""),
                        "non_cash_perks": perks[:2] or ["India College Students Open", "100% Online"],
                        "deadline_iso": dt_end.strftime("%Y-%m-%dT%H:%M:%SZ"),
                        "deadline_display": dt_end.strftime("%b %d, %Y"),
                        "url": url,
                        "eligibility": "India Students Open (100% Online, Free)",
                        "vibe_coder_score": "95% Product & Pitch Fit",
                        "brief": f"Unstop online competition by {(it.get('organisation') or {}).get('name') or 'Partner'}: {title}.",
                        "recommended_stack": "Product Deck + Next.js + Claude/Gemini API",
                        "strategy": "Combine clean product storytelling with a functional live prototype for top Unstop shortlists.",
                        "tags": ["Unstop", "India", "Live Harvest"],
                    })
    except Exception as e:
        print(f"[!] Unstop harvest warning: {e}")
    return harvested


def _vibe_sort_score(item: dict) -> int:
    m = re.search(r"(\d+)", str(item.get("vibe_coder_score", "")))
    return int(m.group(1)) if m else 90


def scout_all_hackathons():
    print("[*] Starting Creative, Design, Game & Vibe-Coding Competition Scout (>24h cutoff)...")
    cutoff_utc = datetime.now(timezone.utc) + timedelta(hours=MIN_HOURS_REMAINING)

    combined = []
    seen_urls = set()
    seen_slugs = set()

    def _add(item: dict):
        if not _is_active(item.get("deadline_iso", ""), min_hours=MIN_HOURS_REMAINING):
            return False
        u = (item.get("url") or "").strip().lower().rstrip("/")
        s = get_slug_key(u)
        if not u or u in seen_urls or (s and s in seen_slugs):
            return False
        seen_urls.add(u)
        if s:
            seen_slugs.add(s)
        combined.append(item)
        return True

    curated_count = sum(1 for item in CURATED_FLAGSHIP_HACKATHONS if _add(item))
    dp_added = sum(1 for x in fetch_devpost_hackathons(min_prize=5000, max_pages=8) if _add(x))
    yl_added = sum(1 for x in fetch_yatslist_hackathons(cutoff_utc) if _add(x))
    un_added = sum(1 for x in fetch_unstop_hackathons(cutoff_utc) if _add(x))

    # Sort primarily by soonest approaching deadline, breaking ties by vibe fit + prize
    combined.sort(
        key=lambda x: (
            _parse_deadline_iso(x.get("deadline_iso")) or datetime.max.replace(tzinfo=timezone.utc),
            -_vibe_sort_score(x),
            -(x.get("prize_usd") or 0),
        )
    )

    os.makedirs(DATA_DIR, exist_ok=True)
    with open(HACKATHONS_JSON, "w") as f:
        json.dump(combined, f, indent=2)

    js_payload = f"window.RADAR_HACKATHONS_DATA = {json.dumps(combined, indent=2)};\n"
    os.makedirs(DASHBOARD_DIR, exist_ok=True)
    with open(os.path.join(DASHBOARD_DIR, "hackathons_data.js"), "w") as f:
        f.write(js_payload)
    with open(os.path.join(BASE_DIR, "hackathons_data.js"), "w") as f:
        f.write(js_payload)

    print(
        f"[+] Hackathon Arena synced cleanly: {len(combined)} active entries (>24h remaining) "
        f"(curated={curated_count}, devpost_new={dp_added}, yatslist_new={yl_added}, unstop_new={un_added})."
    )
    return combined


if __name__ == "__main__":
    scout_all_hackathons()
