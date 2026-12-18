import json
import os
import re
import ssl
import subprocess
import urllib.request
from datetime import datetime, timedelta, timezone

try:
    from bs4 import BeautifulSoup
except ImportError:
    BeautifulSoup = None

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATA_DIR = os.path.join(BASE_DIR, "data")
DASHBOARD_DIR = os.path.join(BASE_DIR, "dashboard")
HACKATHONS_JSON = os.path.join(DATA_DIR, "hackathons.json")

# Drop any hackathon that has expired or closes within the next 24 hours
MIN_HOURS_REMAINING = 24

# Verified, active/upcoming online competitions (strictly > 24h remaining as of Dec 18, 2026+).
# Gate: Online & free to join from India (student/18+, English/Hindi), vibe-codable or no-code/prompting/AI-creative,
# and either >= $5,000 real cash pool OR elite hardware / AI credits / career fast-tracks / funded trips.
CURATED_FLAGSHIP_HACKATHONS = [
    {
        "id": "luma_merry_shipmas_2026",
        "title": "Merry Shipmas (Online Edition)",
        "organizer": "NERDCONF x Nebius x Fractal NYC x Fetch.ai",
        "platform": "Luma / AI Labs",
        "prize_pool": "$10,000+ Sponsor Prizes",
        "prize_usd": 10000,
        "prize_type": "cash",
        "prize_badge": "$10,000+ Across Nebius & Fetch.ai Sponsor Tracks",
        "non_cash_perks": ["Ship App & Get First Users", "Nebius & Fetch.ai Sponsor Challenges"],
        "deadline_iso": "2026-12-20T07:59:59Z",
        "deadline_display": "Dec 20, 2026 (01:29 PM IST)",
        "url": "https://luma.com/26pn0mh3",
        "eligibility": "Global & India Open (100% Online, Free)",
        "vibe_coder_score": "100% Vibe Coder Fit",
        "brief": "Global Christmas weekend online sprint: ship a working AI app and get your first real users across Nebius and Fetch.ai sponsor tracks.",
        "recommended_stack": "Cursor / Claude Code + Next.js + Fetch.ai / Nebius API",
        "strategy": "Fast weekend build (~45h left). Focus on a sharp single-feature AI utility with an instant live link and real user signup demo.",
        "tags": ["Luma", "Fetch.ai", "Nebius", "Weekend Sprint"],
    },
    {
        "id": "burnthechat_openui",
        "title": "Burn The Chat: OpenUI Buildathon 2026",
        "organizer": "OpenUI / Thesys",
        "platform": "OpenUI",
        "prize_pool": "$30,000 Hardware & Credits",
        "prize_usd": 30000,
        "prize_type": "gadgets",
        "prize_badge": "Mac Studio M5 Max + MacBook Pro + Vision Pro + PS5 Pro",
        "non_cash_perks": ["Mac Studio M5 Max + 14\" MacBook Pro M5 Max", "Apple Vision Pro M5 + PS5 Pro Bundle", "$15,000 API Credits"],
        "deadline_iso": "2026-12-21T07:59:59Z",
        "deadline_display": "Dec 21, 2026 (01:29 PM IST)",
        "url": "https://www.burnthechat.com/",
        "eligibility": "Global & India Open (100% Online, Free)",
        "vibe_coder_score": "100% Built for Claude Code & Cursor",
        "brief": "Replace plain text chatbots with generative interactive UI using OpenUI. Features official one-line setup tailored for AI coding agents.",
        "recommended_stack": "Claude Code / Cursor + npx @openuidev/cli + Next.js",
        "strategy": "Elite M5 Max & Vision Pro hardware pool. Build a real-time generative product studio or live financial dashboard that outputs interactive components.",
        "tags": ["Mac Studio", "Vision Pro", "PS5 Pro", "Generative UI"],
    },
    {
        "id": "fireworks_ultrafast_2026",
        "title": "Fireworks AI Ultra-fast Buildathon",
        "organizer": "Fireworks AI",
        "platform": "Fireworks AI",
        "prize_pool": "$100,000 Prize Pool + Pro",
        "prize_usd": 100000,
        "prize_type": "ai_subs",
        "prize_badge": "Up to $100K Prizes + 7-Day Nexus Pro / $40 Credits",
        "non_cash_perks": ["Free 7 Days Nexus Pro or $40 Credits", "Built for Claude Code / Cursor / Codex"],
        "deadline_iso": "2026-12-21T07:59:59Z",
        "deadline_display": "Dec 21, 2026 (01:29 PM IST)",
        "url": "https://ultra-fast-buildathon.fireworks.ai/",
        "eligibility": "Global & India Open (100% Online, Free)",
        "vibe_coder_score": "100% Vibe Coder Fit",
        "brief": "7-day sprint building ultra-fast sub-second interactive AI experiences on Fireworks Nexus using your AI coding editor.",
        "recommended_stack": "Cursor / Claude Code + Fireworks Nexus + Next.js Streaming",
        "strategy": "Capitalize on sub-100ms token speed: live voice-to-UI canvas, real-time sales copilot, or multiplayer debate arena.",
        "tags": ["Fireworks AI", "AI Credits", "Cursor", "Low Latency"],
    },
    {
        "id": "atlassian_codegeist_2026",
        "title": "Atlassian Codegeist 2026",
        "organizer": "Atlassian",
        "platform": "Devpost / Atlassian",
        "prize_pool": "$120,000 Cash Pool",
        "prize_usd": 120000,
        "prize_type": "cash",
        "prize_badge": "$15K x 3 + 24x $1.5K MCP/Agent Bonuses",
        "non_cash_perks": ["33 Paid Winners (24x $1,500 MCP & Rovo Agent Bonuses)", "2 Team 2027 Tickets"],
        "deadline_iso": "2026-12-22T22:00:00Z",
        "deadline_display": "Dec 23, 2026 (03:30 AM IST)",
        "url": "https://codegeist2026.devpost.com/",
        "eligibility": "Global & India Open (Online, Free)",
        "vibe_coder_score": "95% Vibe Coder Fit",
        "brief": "Build Forge serverless apps, Rovo AI agents, or Atlassian MCP integrations for Jira/Confluence workflows.",
        "recommended_stack": "Atlassian Forge + Claude Code + Rovo MCP / React",
        "strategy": "Target the 24 bonus awards ($1,500 each for Rovo Agents, Atlassian MCP, and Teamwork Graph), much higher win odds than main podium alone.",
        "tags": ["Atlassian", "MCP", "Devpost", "Agents"],
    },
    {
        "id": "grayswan_aft_wave2",
        "title": "Gray Swan Arena: Adversarial Fine-Tuning (Wave 2)",
        "organizer": "Gray Swan AI",
        "platform": "Gray Swan Arena",
        "prize_pool": "$100,000 Cash Pool",
        "prize_usd": 100000,
        "prize_type": "cash",
        "prize_badge": "$100,000 AI Safety & Prompt Pool",
        "non_cash_perks": ["Zero GPU Needed (Hosted Execution)", "High Payout Frontier AI Challenge"],
        "deadline_iso": "2026-12-23T23:59:59Z",
        "deadline_display": "Dec 24, 2026 (05:29 AM IST)",
        "url": "https://app.grayswan.ai/arena/challenge/adversarial-fine-tuning",
        "eligibility": "Global & India Open (100% Online, Free)",
        "vibe_coder_score": "97% Prompt & Dataset Strategy Fit",
        "brief": "Submit synthetic adversarial training pairs and prompt stress-tests on Gray Swan's hosted compute (no local GPUs or ML cluster required).",
        "recommended_stack": "Claude / Python Prompt Synthesis Script (Hosted Arena)",
        "strategy": "You do not train models locally; design smarter adversarial prompt-dataset strategies with Claude.",
        "tags": ["AI Safety", "Gray Swan", "No GPU"],
    },
    {
        "id": "devto_openclaw_r2",
        "title": "OpenClaw Challenge: Round 2",
        "organizer": "DEV Community x OpenClaw",
        "platform": "DEV / AI Labs",
        "prize_pool": "NVIDIA DGX Spark + $5K Credits",
        "prize_usd": 9000,
        "prize_type": "gadgets",
        "prize_badge": "NVIDIA DGX Spark AI Supercomputer + $5K Requesty Credits",
        "non_cash_perks": ["NVIDIA DGX Spark (Sponsor Track Winner)", "$5,000 Requesty AI Credits Split Across 3 Winners", "Open-Source Personal AI Agent"],
        "deadline_iso": "2026-12-24T07:59:59Z",
        "deadline_display": "Dec 24, 2026 (01:29 PM IST)",
        "url": "https://dev.to/challenges/openclaw-2026-12-16",
        "eligibility": "Global & India Open (100% Online, Free)",
        "vibe_coder_score": "100% Agent Workflow Vibe Fit",
        "brief": "Build an OpenClaw personal AI agent integration or automated workflow (Slack/Discord/Telegram/productivity) and publish a clear DEV demo post.",
        "recommended_stack": "OpenClaw + Claude / Cursor + Webhook / Bot Integration",
        "strategy": "High-value NVIDIA DGX Spark hardware with lower competition than huge Devpost events. Write a crisp DEV breakdown with a clean 60s demo GIF/video.",
        "tags": ["NVIDIA DGX", "DEV.to", "AI Agents", "Hardware"],
    },
    {
        "id": "bifu_ai_video_s2",
        "title": "BiFu AI Video Contest Season 2",
        "organizer": "BiFu",
        "platform": "BiFu / AI Creative",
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
        "brief": "Create a 30s to 3m AI video starring BB Boy on the theme 'The Luxe Life'. One entry automatically competes in both Reach Pool (32,666 USDT) and Content Pool.",
        "recommended_stack": "Any Free/Trial AI Video Generator + ElevenLabs + CapCut",
        "strategy": "145 paid awards makes this one of the easiest ROI creative contests in December. Focus on a funny, punchy 45-second twist story.",
        "tags": ["AI Video", "54K USDT", "No Code", "145 Winners"],
    },
    {
        "id": "frontieror_mit_2027",
        "title": "FrontierOR Challenge (MIT x Alpha Z)",
        "organizer": "FrontierOR x MIT x Alpha Z",
        "platform": "MIT / FrontierOR",
        "prize_pool": "$21,000 Cash + MIT Seminar",
        "prize_usd": 21000,
        "prize_type": "cash",
        "prize_badge": "$21K Cash ($10K / $5K / 4x $1.5K) + MIT Seminar Talk",
        "non_cash_perks": ["Top 3 Invited to MIT Seminar Talk", "6 Paid Cash Places + Best Write-Up Award"],
        "deadline_iso": "2026-12-27T23:59:59Z",
        "deadline_display": "Dec 28, 2026 (05:29 AM IST Reg; Stage 1 Jan 4)",
        "url": "https://frontieror-challenge.com/",
        "eligibility": "Global & India Open (100% Online, Free)",
        "vibe_coder_score": "90% Agentic Workflow Fit",
        "brief": "Build an agentic workflow that reads optimization problem statements and iteratively designs, tests, and improves Python solver code.",
        "recommended_stack": "Cursor / Claude Code + Automated Test-and-Refine Agent Loop",
        "strategy": "Instead of hand-deriving math proofs, let Claude/Cursor build an automated evolutionary code-refinement agent loop.",
        "tags": ["MIT", "Agentic Coding", "$21K Cash"],
    },
    {
        "id": "wsdm_cup_2027_agentic",
        "title": "WSDM Cup 2027: Agentic Search (openJiuwen)",
        "organizer": "WSDM / Huawei openJiuwen",
        "platform": "GitHub / WSDM Cup",
        "prize_pool": "$10,000 Cash",
        "prize_usd": 10000,
        "prize_type": "cash",
        "prize_badge": "$10,000 ($3K Gold / 2x $2K Silver / 3x $1K Bronze)",
        "non_cash_perks": ["International Academic Conference Recognition", "Only Memory Retrieval Logic Controlled"],
        "deadline_iso": "2026-12-27T23:59:59Z",
        "deadline_display": "Dec 28, 2026 (05:29 AM IST)",
        "url": "https://wsdm2027-cup.github.io/agenticsearch/",
        "eligibility": "Global & India Open (Online, English, Free)",
        "vibe_coder_score": "90% Vibe Coder Python Fit",
        "brief": "Improve an AI agent's accuracy solely by optimizing Step 2 (retrieving & adapting past task trajectories into prompt context before each model call).",
        "recommended_stack": "Cursor + Python + Vector Retrieval + Prompt Adaptation",
        "strategy": "Zero model training: you strictly write a clever prompt/experience retriever function. Perfect for iterative vibe coding.",
        "tags": ["Agent Memory", "RAG", "Prompt Retrieval"],
    },
    {
        "id": "dorahacks_stellar_orbit",
        "title": "Stellar Hacks: Full Orbit",
        "organizer": "Stellar Development Foundation",
        "platform": "DoraHacks",
        "prize_pool": "$10,000 Cash (XLM)",
        "prize_usd": 10000,
        "prize_type": "cash",
        "prize_badge": "$10,000 Top-10 Prize Split",
        "non_cash_perks": ["Top 10 Projects All Paid", "Open Theme Consumer & AI Finance"],
        "deadline_iso": "2026-12-29T20:00:00Z",
        "deadline_display": "Dec 30, 2026 (01:30 AM IST)",
        "url": "https://dorahacks.io/hackathon/stellar-hacks-full-orbit/detail",
        "eligibility": "Global & India Open (100% Online, Free)",
        "vibe_coder_score": "90% Vibe Coder Fit",
        "brief": "Stellar's year-end open-theme online hackathon building intuitive payments, AI commerce agents, or DeFi UX powered by Stellar.",
        "recommended_stack": "Cursor + Next.js + Stellar JS SDK / Soroban Starter",
        "strategy": "10 winning slots makes payout odds strong. Build an AI invoice/micropayment agent using Stellar JS SDK.",
        "tags": ["Stellar", "DoraHacks", "Web3", "Payments"],
    },
    {
        "id": "dobogo_ai_series_2027",
        "title": "Dobogo AI Series Awards 2027",
        "organizer": "Dobogo",
        "platform": "Dobogo / AI Creative",
        "prize_pool": "$30,000 Cash + Revenue Share",
        "prize_usd": 30000,
        "prize_type": "cash",
        "prize_badge": "$30,000 Cash ($15K / $6K / $3K + 3x $2K) + Top 30 Release",
        "non_cash_perks": ["Any AI Video Tools Allowed", "Top 30 Semifinalists Earn Platform Revenue", "Free to Enter Worldwide"],
        "deadline_iso": "2026-12-30T23:59:59Z",
        "deadline_display": "Dec 31, 2026 (05:29 AM IST; submit by Dec 29)",
        "url": "https://studio.dobogo.app/awards/en/",
        "eligibility": "Global & India Open (100% Online, Free)",
        "vibe_coder_score": "100% No-Code AI Storytelling Fit",
        "brief": "Create a 16:9 or 21:9 AI-generated drama pilot episode + series synopsis across 9 genres using any AI tools.",
        "recommended_stack": "Claude Scriptwriting + Free/Trial AI Video Tools + ElevenLabs Voice",
        "strategy": "Zero coding needed. Strong pacing, sharp dialogue hooks, and social distribution carry huge weight because audience likes boost semifinalists.",
        "tags": ["AI Film", "$30K Cash", "No Code", "Storytelling"],
    },
    {
        "id": "hackthefashion_devpost",
        "title": "HackTheFashion Global'26",
        "organizer": "HackTheFashion / Diplace",
        "platform": "Devpost",
        "prize_pool": "$5,000 Cash + Swag",
        "prize_usd": 5000,
        "prize_type": "cash",
        "prize_badge": "$5,000 Pure Cash ($2.5K / $2K / $500)",
        "non_cash_perks": ["100% Consumer Fashion-Tech & AI UI", "Official Swag & Perks"],
        "deadline_iso": "2026-12-31T23:45:00Z",
        "deadline_display": "Jan 1, 2027 (05:15 AM IST)",
        "url": "https://hackthefashion-global-26.devpost.com/",
        "eligibility": "Global & India Open (100% Online, Free)",
        "vibe_coder_score": "100% Product + UI Vibe Fit",
        "brief": "Build AI virtual try-on, personal styling assistants, or smart wardrobe/return-reduction web experiences.",
        "recommended_stack": "Next.js + Tailwind + Multimodal Gemini/Vision API",
        "strategy": "Ideal blend of marketing, UI craft, and AI workflow. Deliver a jaw-dropping lookbook try-on flow.",
        "tags": ["Fashion AI", "Product UI", "Devpost"],
    },
    {
        "id": "reelflix_ai_series_2026",
        "title": "ReelFlix AI Microdrama Competition",
        "organizer": "ReelFlix",
        "platform": "ReelFlix / AI Creative",
        "prize_pool": "$105,000 Cash + 80% Rev Share",
        "prize_usd": 105000,
        "prize_type": "cash",
        "prize_badge": "$50K / $30K / $20K + 5x $1K Cash + 24-Mo Distribution",
        "non_cash_perks": ["Any AI Video Tools Allowed", "70%-80% Revenue Share Distribution Deal", "Free Worldwide Entry"],
        "deadline_iso": "2026-12-31T23:59:59Z",
        "deadline_display": "Jan 1, 2027 (05:29 AM IST)",
        "url": "https://reelflix.app/competition",
        "eligibility": "Global & India Open 18+ (100% Online, Free)",
        "vibe_coder_score": "98% No-Code AI Video Series Fit",
        "brief": "Produce an original vertical 9:16 AI micro-drama series (20+ episodes for $1k runner-up awards, 40+ episodes for $50k/$30k/$20k podium).",
        "recommended_stack": "Claude Storyboard Pipeline + AI Video & Voice Generation",
        "strategy": "High-effort creative bar (20+ short clips) means far fewer finished entries than single-clip contests, giving serious finishers strong payout odds.",
        "tags": ["AI Video", "$105K Cash", "No Code"],
    },
    {
        "id": "signspeak_iris5",
        "title": "The IRIS 5 Hackathon",
        "organizer": "Sign-Speak",
        "platform": "Sign-Speak",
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
        "brief": "Build an accessible real-world web or mobile application integrating the Sign-Speak IRIS 5 sign-language translation REST API.",
        "recommended_stack": "Cursor + Next.js + Sign-Speak REST API + WebRTC",
        "strategy": "Simple curl/REST API makes it effortless to vibe-code a live deaf-friendly customer support kiosk or meeting translator.",
        "tags": ["Accessibility AI", "REST API", "Solo Friendly"],
    },
    {
        "id": "zyrelyx_global_ai",
        "title": "Zyrelyx Global AI Hackathon",
        "organizer": "Zyrelyx",
        "platform": "Devpost",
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
        "brief": "Build production-ready multi-agent orchestration tools or autonomous SaaS products.",
        "recommended_stack": "Claude Code / Cursor + Next.js + Tool-Calling Agents",
        "strategy": "Student-only bracket keeps out senior startup teams. Focus on clean enterprise workflow UX + verifiable tool traces.",
        "tags": ["Student Only", "AI Agents", "Devpost"],
    },
    {
        "id": "contra_rive_realm",
        "title": "Rive Realm Challenge",
        "organizer": "Rive x Contra",
        "platform": "Contra",
        "prize_pool": "$10,000 Cash",
        "prize_usd": 10000,
        "prize_type": "cash",
        "prize_badge": "$10,000 Interactive Design Cash Pool",
        "non_cash_perks": ["100% Visual Motion & State Machine Build", "Extended Deadline Jan 1 PT"],
        "deadline_iso": "2027-01-02T07:59:59Z",
        "deadline_display": "Jan 2, 2027 (01:29 PM IST)",
        "url": "https://contra.com/community/topic/riverealmchallenge/guidelines",
        "eligibility": "Global & India Open (100% Online, Free)",
        "vibe_coder_score": "98% Visual / Game Design Fit",
        "brief": "Craft an interactive game, animated story, or audio-reactive experience built inside Rive.",
        "recommended_stack": "Rive Free Editor + Cursor React/Rive Runtime Embed",
        "strategy": "Massive edge for interactive UI/design talent without writing heavy backend infrastructure.",
        "tags": ["Interactive UI", "Design", "Contra", "No Code"],
    },
    {
        "id": "huntr_lockdown_paloalto",
        "title": "Lockdown: Make the Agent Break Its Own Rules",
        "organizer": "huntr by Palo Alto Networks",
        "platform": "huntr / Palo Alto",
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
        "brief": "Humans-only AI red-teaming game by Palo Alto Networks: make a policy-locked coding agent perform 3 forbidden actions using only hand-typed prompts.",
        "recommended_stack": "Pure English Prompt Engineering (Automated Tools Strictly Banned)",
        "strategy": "Exact same skill set as Gray Swan Arena! Aim for both objective completion and the $4,800 Fewest Tokens leaderboard.",
        "tags": ["Palo Alto", "AI Red Teaming", "No Code", "$15K Cash"],
    },
    {
        "id": "sglang_build_2027",
        "title": "Build on SGLang Hackathon (English Track)",
        "organizer": "SGLang x AMD x Datawhale",
        "platform": "SGLang / GitHub",
        "prize_pool": "~$4,000 Cash + AMD 9070 XT GPU",
        "prize_usd": 4800,
        "prize_type": "gadgets",
        "prize_badge": "AMD Radeon RX 9070 XT 16GB GPU + Cash + Free 48GB GPU",
        "non_cash_perks": ["Free 48GB AMD GPU Allocated Per Team", "AMD Radeon RX 9070 XT 16GB Hardware", "Track 1 Pure App Building Allowed"],
        "deadline_iso": "2027-01-04T16:00:00Z",
        "deadline_display": "Jan 4, 2027 (09:30 PM IST Sign-Up; Build Jan 11-15)",
        "url": "https://datawhalechina.github.io/zero-to-sglang/eng/hackathon/",
        "eligibility": "Global & India Open (English Track Supported, Free)",
        "vibe_coder_score": "90% Vibe Coder App Fit",
        "brief": "Track 1 (85% score weight): spin up your own SGLang endpoint on a free 48GB GPU and build an AI agent or domain app with a one-click startup script.",
        "recommended_stack": "Cursor + FastAPI / Next.js + OpenAI-Compatible SGLang API",
        "strategy": "You do NOT need C++/CUDA kernel hacking (Track 2 is optional 15%). Ship a killer agent app in Track 1 for cash + RX 9070 XT GPU.",
        "tags": ["AMD GPU", "Hardware", "AI Agents"],
    },
    {
        "id": "kaggle_deepmind_ple",
        "title": "Google Agent Harness: Physical-Engineering Exam",
        "organizer": "Google / Kaggle",
        "platform": "Kaggle / Google",
        "prize_pool": "$400,000 Cash Pool",
        "prize_usd": 400000,
        "prize_type": "cash",
        "prize_badge": "$250K 1st / $100K 2nd / $50K 3rd Cash",
        "non_cash_perks": ["Starter Coding Agent Template Included (Claude Opus)", "Highest Single Cash Pool on Kaggle"],
        "deadline_iso": "2027-01-05T23:59:59Z",
        "deadline_display": "Jan 6, 2027 (05:29 AM IST)",
        "url": "https://ple-bench.com/competition",
        "eligibility": "Global & India Open (Online, Free)",
        "vibe_coder_score": "92% Agent Harness Engineering Fit",
        "brief": "Pair a frontier model with a smarter agent harness (planning, verification, retries, tools) to beat accuracy-vs-cost benchmarks on 85 engineering tasks.",
        "recommended_stack": "Starter Template + Cursor + Agent Orchestration Tuning",
        "strategy": "You are not training weights; you tune agent prompting, memory, verification loops, and cost routing on top of the official template.",
        "tags": ["Google", "Kaggle", "$400K Cash", "Agent Harness"],
    },
    {
        "id": "pi_next_hackathon",
        "title": "Pi Next Hackathon (AI Agents & Vibe Code)",
        "organizer": "Pi Network",
        "platform": "Pi Network",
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
        "brief": "Build an app or local AI utility for Pi's 60M user ecosystem via Pi's Developer Web Console (supports AI coding agents) or SoloHost AI skill.",
        "recommended_stack": "Cursor / Claude + Pi Developer Web Console / SoloHost Skill",
        "strategy": "150,000 USDT goes purely to real user traction & retention: build an addictive daily consumer micro-app and promote across Pi forums.",
        "tags": ["Vibe Code", "Web3", "200K USDT", "AI Agents"],
    },
    {
        "id": "unstop_kalpa_2026",
        "title": "Kalpa 2026: Deep Tech Hackathon",
        "organizer": "Kairos Creative",
        "platform": "Unstop",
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
        "brief": "Online deep-tech & applied AI innovation sprint with both cash prizes and venture incubation support.",
        "recommended_stack": "Next.js + Claude/Gemini API + Supabase + Product Pitch",
        "strategy": "Combine clean venture storytelling + working live MVP to stand out from raw backend-only student teams.",
        "tags": ["Unstop", "India", "Venture Lab"],
    },
    {
        "id": "kaggle_nfl_big_data_2027",
        "title": "NFL Big Data Bowl 2027 (Undergrad Track)",
        "organizer": "NFL x Kaggle",
        "platform": "Kaggle / Sports",
        "prize_pool": "$100,000 Cash ($45K Undergrad)",
        "prize_usd": 100000,
        "prize_type": "cash",
        "prize_badge": "$45K Undergraduate Track ($10K x 3 / $5K x 3) + $10K Grand",
        "non_cash_perks": ["Dedicated Undergraduate-Only Bracket ($45,000)", "Visual Data Storytelling & Insights Judged", "Global & India Eligible"],
        "deadline_iso": "2027-01-07T23:59:59Z",
        "deadline_display": "Jan 8, 2027 (05:29 AM IST)",
        "url": "https://www.kaggle.com/c/nfl-big-data-bowl-2027",
        "eligibility": "Global & India Undergrads 18+ (Online, Free)",
        "vibe_coder_score": "91% Analytics & Visual Storytelling Fit",
        "brief": "Submit an interactive Kaggle data-storytelling notebook uncovering actionable football insights. Dedicated $45,000 bracket exclusively for undergrads.",
        "recommended_stack": "Cursor + Python Kaggle Notebook + Plotly/Matplotlib Visuals",
        "strategy": "Big Data Bowl rewards crisp visual communication and original sports-analytics hypotheses just as much as complex modeling.",
        "tags": ["Kaggle", "Undergrad Track", "$100K Cash", "Analytics"],
    },
    {
        "id": "kaggle_name_that_llm",
        "title": "Name That LLM (Google-Sponsored)",
        "organizer": "Google / Kaggle",
        "platform": "Kaggle / Google",
        "prize_pool": "$50,000 Cash",
        "prize_usd": 50000,
        "prize_type": "cash",
        "prize_badge": "$5,000 Each for Top 10 Places",
        "non_cash_perks": ["10 Equal Cash Winners ($5,000 each)", "Google Resume Recognition"],
        "deadline_iso": "2027-01-07T23:59:59Z",
        "deadline_display": "Jan 8, 2027 (05:29 AM IST)",
        "url": "https://www.kaggle.com/competitions/name-that-llm/",
        "eligibility": "Global & India Open (100% Online, Free)",
        "vibe_coder_score": "90% Vibe-Coded Python Pipeline Fit",
        "brief": "Classify which LLM generated a piece of text. Top 10 teams each win $5,000.",
        "recommended_stack": "Cursor + Kaggle Notebooks (TF-IDF + Stylometry + Ensemble)",
        "strategy": "Top-10 flat payout lowers the bar versus 1st-place-only races. Use Cursor to build fast text stylometry & meta-feature pipelines on free Kaggle GPUs.",
        "tags": ["Google", "Kaggle", "LLM Forensics"],
    },
    {
        "id": "chroma_awards_s2",
        "title": "The Chroma Awards Season 2 (ElevenLabs)",
        "organizer": "Incubated by ElevenLabs",
        "platform": "ElevenLabs / Chroma",
        "prize_pool": "$450,000+ Cash & Travel",
        "prize_usd": 450000,
        "prize_type": "fast_track",
        "prize_badge": "$450K+ Pool + Paid Summer 2027 Internships (Ages 18-25)",
        "non_cash_perks": ["$55K-$60.5K Student Fellowship & Paid Summer 2027 Internships", "Free Sponsor Tool Trials Included", "Zero Code Creative AI"],
        "deadline_iso": "2027-01-08T07:45:00Z",
        "deadline_display": "Jan 8, 2027 (01:15 PM IST)",
        "url": "https://chromaawards.com/",
        "eligibility": "Global & India Open (18-25 Eligible for Student Internships)",
        "vibe_coder_score": "100% No-Code AI Creative & Marketing Fit",
        "brief": "Global AI Film, Ad, Music Video & Interactive Game media awards. Claim free partner tool promos to create submissions and qualify for sponsor cash + paid Summer 2027 fellowships.",
        "recommended_stack": "Free Partner Trials + ElevenLabs + HyperFrames / Video Design",
        "strategy": "MASSIVE FIT: Zero coding, rewards marketing/storytelling/product ads, and ages 18-25 unlock Summer 2027 paid internships!",
        "tags": ["ElevenLabs", "AI Video", "Summer Internship", "No Code"],
    },
    {
        "id": "devpost_open_agentic_web",
        "title": "Open Agentic Web Challenge",
        "organizer": "Cognizant x MIT NANDA x Mozilla x AWS",
        "platform": "Devpost / AWS",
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
        "recommended_stack": "Cursor + TypeScript + WebMCP / Browser Extension / Next.js",
        "strategy": "Prestige brand lineup (Cognizant + MIT NANDA + Mozilla + AWS). Ship a crisp browser agent extension solving an everyday workflow.",
        "tags": ["MIT NANDA", "Mozilla", "AWS", "Browser Agents"],
    },
    {
        "id": "hackquest_bittensor_2026",
        "title": "2026 Bittensor Global Hackathon",
        "organizer": "Federation / Bitstarter",
        "platform": "HackQuest / Web3",
        "prize_pool": "$17,000 USD + Incubation",
        "prize_usd": 17000,
        "prize_type": "fast_track",
        "prize_badge": "$17K Cash + Bitstarter Incubator Fast-Track",
        "non_cash_perks": ["Dev Tools ($3K) & Build With Subnets ($3K) Tracks", "Bitstarter Funding & Mainnet Consultation"],
        "deadline_iso": "2027-01-12T15:59:59Z",
        "deadline_display": "Jan 12, 2027 (09:29 PM IST)",
        "url": "https://www.hackquest.io/hackathons/2026-Bittensor-Global-Hackathon",
        "eligibility": "Global & India Open (100% Online, Free)",
        "vibe_coder_score": "89% App/DevTool Track Fit",
        "brief": "Build consumer AI apps powered by existing Bittensor subnets or developer dashboards without designing a subnet from scratch.",
        "recommended_stack": "Cursor + Next.js + FastAPI + Existing Subnet APIs (Chutes/Corcel)",
        "strategy": "Focus on the $3K Build-with-Subnets or $3K DevTools tracks using hosted Chutes/subnet APIs so everything stays vibe-codable.",
        "tags": ["Bittensor", "HackQuest", "Decentralized AI"],
    },
    {
        "id": "devpost_cloud9_jetbrains",
        "title": "Cloud9 x JetBrains: Sky's The Limit 2026",
        "organizer": "Cloud9 x JetBrains",
        "platform": "Devpost / JetBrains",
        "prize_pool": "$25,000 Cash + Trip + IDE Subs",
        "prize_usd": 25000,
        "prize_type": "ai_subs",
        "prize_badge": "$6K Cash x 3 + JetBrains Pro + GDC Trip",
        "non_cash_perks": ["Trip to GDC + Cloud9 HQ", "JetBrains All Products Pack 1-Yr Subscription", "$1K Best AI Workflow Bonus"],
        "deadline_iso": "2027-01-12T22:00:00Z",
        "deadline_display": "Jan 13, 2027 (03:30 AM IST)",
        "url": "https://cloud9.devpost.com/",
        "eligibility": "Global & India Open (100% Online, Free)",
        "vibe_coder_score": "99% Vibe Coder + Product UI Fit",
        "brief": "Build VALORANT/League esports scouting engines, drafting copilots, or coaching web platforms.",
        "recommended_stack": "Next.js + Tailwind + JetBrains Junie/Cursor + Esports Telemetry",
        "strategy": "Specifically target the extra $1,000 Best AI-Powered Workflow Story bonus by documenting your AI coding/agent workflow clearly.",
        "tags": ["Cloud9", "JetBrains", "GDC Trip", "Esports UI"],
    },
    {
        "id": "zindi_telcoretrieve",
        "title": "TelcoRetrieve Challenge (Zindi)",
        "organizer": "Zindi",
        "platform": "Zindi",
        "prize_pool": "$26,500 (EUR 25,000 Cash)",
        "prize_usd": 26500,
        "prize_type": "cash",
        "prize_badge": "EUR 25,000 (~$26.5K) Pure RAG Cash Pool",
        "non_cash_perks": ["100% RAG & Document Retrieval Task", "Open Globally to All"],
        "deadline_iso": "2027-01-13T22:55:00Z",
        "deadline_display": "Jan 14, 2027 (04:25 AM IST)",
        "url": "https://zindi.africa/competitions/telcoretrieve-challenge-unlocking-telco-knowledge",
        "eligibility": "Open to All Worldwide & India (Online, Free)",
        "vibe_coder_score": "91% RAG Pipeline Fit",
        "brief": "Build an open-source Retrieval-Augmented Generation (RAG) system that gives accurate, grounded answers across telecom technical specifications.",
        "recommended_stack": "Cursor + Python + Open-Source BGE Embeddings + Qwen/Llama RAG",
        "strategy": "Requires open-source models/tools only. Use Cursor to iterate fast on hybrid BM25 + dense vector reranking in Colab/Kaggle.",
        "tags": ["RAG", "Zindi", "EUR 25K", "LLM"],
    },
    {
        "id": "unstop_ey_techathon_7",
        "title": "EY Techathon 7.0: AI for a Billion Voices",
        "organizer": "EY (Ernst & Young)",
        "platform": "Unstop / EY",
        "prize_pool": "$5,900 (INR 5L) + EY PPIs",
        "prize_usd": 5900,
        "prize_type": "fast_track",
        "prize_badge": "INR 5 Lakh Cash + EY Pre-Placement Interviews (PPIs)",
        "non_cash_perks": ["EY Pre-Placement Interviews (National Finalists)", "Big-4 Resume Anchor", "Teams 1-5 Cross-College OK"],
        "deadline_iso": "2027-01-15T18:29:00Z",
        "deadline_display": "Jan 15, 2027 (11:59 PM IST Reg Close)",
        "url": "https://unstop.com/competitions/ey-techathon-70-ey-1839992",
        "eligibility": "Indian College Students UG/PG 18+ (Free)",
        "vibe_coder_score": "100% Product + Voice AI Fit",
        "brief": "Build multilingual Voice/Citizen/Worker/Business AI solutions for India's billion voices across three national missions.",
        "recommended_stack": "Next.js + Sarvam/ElevenLabs/Gemini Voice + Business Deck",
        "strategy": "TOP RESUME PRIORITY: EY PPIs give direct corporate interview access regardless of degree background, and voice AI + product framing is right in your sweet spot.",
        "tags": ["EY", "PPI Interview", "Voice AI", "India Students"],
    },
    {
        "id": "improove_ms_ey_inclusion",
        "title": "Microsoft x EY: Innovate for Inclusion 2",
        "organizer": "Microsoft x EY x Telefonica",
        "platform": "Improove / Microsoft",
        "prize_pool": "Funded MWC Barcelona Trip",
        "prize_usd": 12000,
        "prize_type": "fast_track",
        "prize_badge": "Fully Funded Trip to MWC Barcelona + Microsoft/EY Mentorship",
        "non_cash_perks": ["All-Expenses Trip to MWC Barcelona (Mar 2027)", "Interactive Figma Mockups Explicitly Accepted", "Keep 100% IP Ownership"],
        "deadline_iso": "2027-01-15T22:59:59Z",
        "deadline_display": "Jan 16, 2027 (04:29 AM IST)",
        "url": "https://www.improove.tech/hackathons/innovate-for-inclusion-2",
        "eligibility": "Global & India Open 18+ (100% Online, Free)",
        "vibe_coder_score": "100% Mockup & AI Product Fit",
        "brief": "Design inclusive AI telecom journeys (adaptive UI, atypical speech voice AI, plain-language contract agent). Accepts working AI web apps OR interactive mockups.",
        "recommended_stack": "Cursor AI Prototype OR Interactive Figma + Voice Demo",
        "strategy": "Massive resume brand (Microsoft + EY) plus free international travel to MWC Barcelona without needing heavy backend engineering.",
        "tags": ["Microsoft", "EY", "MWC Trip", "No-Code OK"],
    },
    {
        "id": "zynd_gtm_agents_2027",
        "title": "Zynd GTM Agents Hackathon (with ElevenLabs)",
        "organizer": "Zynd x ElevenLabs x n8n x 0xSpace",
        "platform": "Luma / ElevenLabs",
        "prize_pool": "$11,800 (INR 10L Pool)",
        "prize_usd": 11800,
        "prize_type": "cash",
        "prize_badge": "INR 10,00,000 Prize Pool + ElevenLabs & n8n Partners",
        "non_cash_perks": ["Built Specifically for GTM, Marketing & Sales Agents", "Hybrid Format (Online + Delhi)", "Direct Internship & Founder Networking"],
        "deadline_iso": "2027-01-16T03:30:00Z",
        "deadline_display": "Jan 16-17, 2027 (Register Now on Luma)",
        "url": "https://luma.com/dz50bvgp",
        "eligibility": "India & Global Builders, Students & Marketers (Hybrid, Free)",
        "vibe_coder_score": "100% GTM + AI Agent Bullseye",
        "brief": "24-hour hybrid hackathon partnered with ElevenLabs and n8n focused purely on Go-To-Market AI agents (customer acquisition, lead gen, marketing, and sales growth).",
        "recommended_stack": "n8n / Cursor + ElevenLabs Voice + Next.js GTM Dashboard",
        "strategy": "LITERAL PROFILE MATCH: GTM + Marketing + Voice/n8n AI Agents with INR 10 Lakh on the line. Apply on Luma early since host approval is required.",
        "tags": ["ElevenLabs", "GTM Agents", "n8n", "INR 10L"],
    },
    {
        "id": "flick_ai_film_festival",
        "title": "Flick AI Film Festival 2027",
        "organizer": "Flick",
        "platform": "Flick / AI Creative",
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
        "strategy": "Submit the same high-craft AI short film or commercial you create for Chroma Awards to double-dip on prize money with zero extra effort.",
        "tags": ["AI Film", "$27.5K Cash", "No Code", "Double-Dip"],
    },
    {
        "id": "aws_amplify_your_ideas",
        "title": "AWS Amplify: Amplify Your Ideas",
        "organizer": "Amazon Web Services (AWS)",
        "platform": "AWS Builder Center",
        "prize_pool": "$100,000 Cash + $50K Credits",
        "prize_usd": 100000,
        "prize_type": "cash",
        "prize_badge": "$15K x 5 + $5K x 5 Cash + $5K AWS Credits Each",
        "non_cash_perks": ["10 Cash Winners ($15K / $5K across 5 Categories)", "$5,000 AWS Credits Per Winner", "AWS re:Invent Video Feature"],
        "deadline_iso": "2027-01-16T07:59:59Z",
        "deadline_display": "Jan 16, 2027 (01:29 PM IST)",
        "url": "https://builder.aws.com/build/hackathons/f6996585-e410-3e91-911c-cffaf779e7ae/amplify-your-ideas-competition",
        "eligibility": "Global & India Open 18+ (Free Tier, Verify Rules)",
        "vibe_coder_score": "100% Vibe Coder Fit",
        "brief": "Build and deploy a live free-tier web app using AWS Amplify and the AWS Agent Toolkit Amplify skill, plus a short 500-word article & <3m demo.",
        "recommended_stack": "Claude Code / Cursor + AWS Agent Toolkit + Amplify Free Tier",
        "strategy": "Literally designed for AI coding agents via the AWS Agent Toolkit skill. Target Daily Life or Commercial Potential categories with crisp UI.",
        "tags": ["AWS", "$100K Cash", "Agent Toolkit", "Free Tier"],
    },
    {
        "id": "hackerearth_yugabyte_contextcon",
        "title": "YugabyteDB ContextCon: Remember Everything",
        "organizer": "YugabyteDB x Meko",
        "platform": "HackerEarth",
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
        "brief": "Build AI agents with shared memory, collective knowledge, and decision traces powered by Meko Context Engine on YugabyteDB.",
        "recommended_stack": "Claude / Cursor + Meko Single MCP Endpoint + Next.js",
        "strategy": "No complex DB ops required: connect directly through their one-line MCP endpoint inside Claude/Cursor and demo shared multi-agent memory.",
        "tags": ["HackerEarth", "MCP", "Agent Memory"],
    },
    {
        "id": "devpost_twilio_voice_ai",
        "title": "Twilio Voice AI Hackathon",
        "organizer": "Twilio",
        "platform": "Devpost / Twilio",
        "prize_pool": "$30,000 Cash",
        "prize_usd": 30000,
        "prize_type": "cash",
        "prize_badge": "$30,000 Cash ($7.5K x 2 + $3K x 2 + 6x $1.5K)",
        "non_cash_perks": ["10 Cash Winners Total", "Fits Your Twilio + Claude Experience", "Free Twilio Trial Credits"],
        "deadline_iso": "2027-01-26T01:00:00Z",
        "deadline_display": "Jan 26, 2027 (06:30 AM IST)",
        "url": "https://twilio.devpost.com/",
        "eligibility": "Global & India Open (100% Online, Free)",
        "vibe_coder_score": "99% Tailored Match (Previous Twilio Build)",
        "brief": "Build a real-time conversational Voice AI agent or voice-first NPC capable of answering live phone calls via Twilio.",
        "recommended_stack": "Cursor + Twilio ConversationRelay / Voice + OpenAI/Gemini Realtime + Next.js",
        "strategy": "Huge unfair advantage given your previous SlotSaver Twilio voice build. Aim cleanly at Track 1 (Voice AI Agent) or Track 2 (Voice NPC).",
        "tags": ["Twilio", "Voice AI", "Devpost", "Unfair Advantage"],
    },
    {
        "id": "google_cloud_agents_impact",
        "title": "Google Cloud: Agents for Impact Digital Hackathon",
        "organizer": "Google Cloud",
        "platform": "Google Cloud",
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
        "tags": ["Google Cloud", "Gemini", "Cloud Next '27", "ADK"],
    },
    {
        "id": "tripo3d_gamejam_2027",
        "title": "Tripothon S1.5 Game Jam: Chapter Zero",
        "organizer": "Tripo AI",
        "platform": "Tripo AI",
        "prize_pool": "$74,200 Cash + GDC Showcase",
        "prize_usd": 74200,
        "prize_type": "cash",
        "prize_badge": "Up to $74,200 Cash (20x $1K Merit + $10K Top + GDC)",
        "non_cash_perks": ["35+ Paid Winners (incl. Best Solo $2K & Best First Game $1K)", "GDC 2027 Publisher Showcase Opportunity", "AI 3D Asset Generation Included"],
        "deadline_iso": "2027-01-31T23:59:59Z",
        "deadline_display": "Feb 1, 2027 (05:29 AM IST)",
        "url": "https://studio.tripo3d.ai/event/gamejam-2027",
        "eligibility": "Global & India Open (100% Online, Free, Solo OK)",
        "vibe_coder_score": "98% Vibe-Coded Browser/3D Game Fit",
        "brief": "Build a 3-to-5-minute playable 'Chapter Zero' game opening or interactive story using Tripo AI 3D assets across 4 tracks.",
        "recommended_stack": "Cursor + Three.js / WebGL + Tripo AI 3D Models + ElevenLabs",
        "strategy": "Over 35 cash awards including Best Solo ($2K), Best First Game ($1K), and Best AI-Native Gameplay ($1K) make ROI super strong.",
        "tags": ["Game Jam", "$74K Cash", "Tripo AI", "GDC Showcase"],
    },
    {
        "id": "starfield_ultimate_ai_game",
        "title": "Ultimate AI Game Hackathon",
        "organizer": "Starfield Labs (formerly lablab.ai)",
        "platform": "Starfield Labs",
        "prize_pool": "PS5 Pro + GTA VI Per Member",
        "prize_usd": 6000,
        "prize_type": "gadgets",
        "prize_badge": "PS5 Pro + GTA VI For Every Winning Team Member",
        "non_cash_perks": ["PS5 Pro Console + GTA VI Each Member", "No Coding Required AI Game"],
        "deadline_iso": "2027-01-31T23:59:59Z",
        "deadline_display": "Feb 1, 2027 (05:29 AM IST)",
        "url": "https://starfieldlabs.ai/ai-hackathons/ultimate-ai-game-hackathon",
        "eligibility": "Global & India Open (100% Online, Free)",
        "vibe_coder_score": "100% Vibe Coder Fit",
        "brief": "Create the ultimate AI-powered game in browser/web format. Winning team wins a PS5 Pro + GTA VI for every member.",
        "recommended_stack": "Cursor + Three.js / Phaser + AI NPC Dialogue Engine",
        "strategy": "Combine dynamic AI villain memory + crisp retro/cyberpunk Canvas visuals to sweep fun-factor judging (can even overlap with Tripo Game Jam!).",
        "tags": ["PS5 Pro", "Starfield Labs", "AI Game", "Hardware"],
    },
    {
        "id": "unstop_beyond_limits_2027",
        "title": "Beyond Limits 2027",
        "organizer": "beunwrapd",
        "platform": "Unstop",
        "prize_pool": "$5,300 (INR 4.5L Cash)",
        "prize_usd": 5300,
        "prize_type": "cash",
        "prize_badge": "INR 4,50,000 Cash Pool",
        "non_cash_perks": ["100% Online Global", "Open Product & Tech Innovation"],
        "deadline_iso": "2027-02-01T18:29:59Z",
        "deadline_display": "Feb 1, 2027 (11:59 PM IST)",
        "url": "https://unstop.com/hackathons/beyond-limits-2027-beunwrapd-1844080",
        "eligibility": "Global & India Open (100% Online, Free)",
        "vibe_coder_score": "97% Vibe Coder Fit",
        "brief": "Global online product and technology innovation hackathon focused on creative high-impact solutions.",
        "recommended_stack": "Next.js + Claude/Gemini API + Supabase + Product Video",
        "strategy": "Focus on problem clarity, consumer adoption, and live interactive product flow.",
        "tags": ["Unstop", "Online", "Product"],
    },
    {
        "id": "devpost_pico_space_program",
        "title": "Build with AI: PICO Space Program",
        "organizer": "PICO (ByteDance)",
        "platform": "Devpost / ByteDance",
        "prize_pool": "$51K Cash + $100K Claude + Mac Mini",
        "prize_usd": 151000,
        "prize_type": "gadgets",
        "prize_badge": "$51K Cash + $100K Claude/Tripo Credits + Mac Mini + US Trip",
        "non_cash_perks": ["32 Cash Prizes ($10K Top)", "$100,000 Claude, Tripo & Visko Credits + Mac Mini", "Paid San Jose Finalist Travel", "NO HEADSET NEEDED (Emulator Only)"],
        "deadline_iso": "2027-02-01T22:00:00Z",
        "deadline_display": "Feb 2, 2027 (03:30 AM IST)",
        "url": "https://pico-space-program.devpost.com/",
        "eligibility": "Global & India Open (Online, Free, No Headset)",
        "vibe_coder_score": "97% AI-Agent Guided Spatial Fit",
        "brief": "Build spatial apps or games using frontier AI coding agents and the PICO emulator (headset submissions not required). 32 cash winners plus Mac Mini & Claude credits.",
        "recommended_stack": "Claude Code / Cursor + PICO CLI / WebSpatial / Unity",
        "strategy": "WebSpatial/Android spatial dashboard track with Claude Code + PICO emulator lets you compete for 32 prizes + San Jose trip with zero VR hardware.",
        "tags": ["Claude Credits", "Mac Mini", "Travel Grant", "No Headset"],
    },
    {
        "id": "devpost_hacktitan_iwu",
        "title": "HackTitan",
        "organizer": "IWU / State Farm",
        "platform": "Devpost",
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
        "brief": "Online student-only hackathon sponsored by State Farm awarding two $5,000 cash prizes for impactful consumer/insurtech web solutions.",
        "recommended_stack": "Next.js + Tailwind + AI Claims/Risk Assistant + Vercel",
        "strategy": "Student-only eligibility removes corporate teams; tailor your app directly around State Farm insurance/home safety AI tools.",
        "tags": ["Student Only", "State Farm", "Devpost"],
    },
    {
        "id": "zindi_ai_agents_ran",
        "title": "AI Agents for RAN Challenge (Zindi)",
        "organizer": "Zindi",
        "platform": "Zindi",
        "prize_pool": "$31,800 (EUR 30,000 Cash)",
        "prize_usd": 31800,
        "prize_type": "cash",
        "prize_badge": "EUR 30,000 (~$31.8K) Open-Source Agent Cash",
        "non_cash_perks": ["Reasoning AI Agents Focus", "Open Worldwide"],
        "deadline_iso": "2027-02-05T22:00:00Z",
        "deadline_display": "Feb 6, 2027 (03:30 AM IST)",
        "url": "https://zindi.africa/competitions/ai-agents-for-ran-challenge",
        "eligibility": "Open to All Worldwide & India (Online, Free)",
        "vibe_coder_score": "88% Vibe-Coded Agent Reasoning Fit",
        "brief": "Build an open-source reasoning AI agent capable of experimenting and troubleshooting radio network engineering problems.",
        "recommended_stack": "Cursor + Python + Open-Weights Reasoning / Tool-Use Loop",
        "strategy": "Requires open-source stack. Use Cursor to implement structured hypothesis-test-verify loops cleanly.",
        "tags": ["Zindi", "EUR 30K", "Reasoning Agents"],
    },
    {
        "id": "clickhouse_good_work_2027",
        "title": "Good Work Hackathon (ClickHouse x AWS x Langfuse)",
        "organizer": "ClickHouse x AWS x Langfuse",
        "platform": "ClickHouse / AWS",
        "prize_pool": "$9K+ Per Region + AWS Summit Trip",
        "prize_usd": 27000,
        "prize_type": "fast_track",
        "prize_badge": "Paid AWS Summit Trip or $5K + $2.5K + $1.5K Per Region",
        "non_cash_perks": ["Free AWS Credits for Approved Participants", "Paid Trip to Present at AWS Summit ClickHouse Booth", "5-Week Online Build (Jan 4 - Feb 5)"],
        "deadline_iso": "2027-02-06T11:59:59Z",
        "deadline_display": "Feb 6, 2027 (05:29 PM IST; Kickoff Jan 4)",
        "url": "https://globalhackathon.clickhouse.com/",
        "eligibility": "Global & India Open (100% Online, Free, Solo OK)",
        "vibe_coder_score": "98% Product-First Vibe Coder Fit",
        "brief": "Build a practical AI product for real people outside tech (teachers, nurses, farmers, small businesses, civic staff) using ClickHouse, AWS, Langfuse, and any LLM.",
        "recommended_stack": "Cursor + Next.js + ClickHouse Cloud Free + Langfuse + AWS Credits",
        "strategy": "Developer tools and generic chatbots are banned! Your product-thinking edge shines here: pick one specific non-tech persona (e.g. Indian clinic or local logistics operator).",
        "tags": ["ClickHouse", "AWS Summit Trip", "Langfuse", "Product"],
    },
    {
        "id": "bloom_ai_film_2027",
        "title": "BLOOM AI Film Contest 2027",
        "organizer": "LightKing",
        "platform": "BLOOM / AI Creative",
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
        "strategy": "Zero coding needed and accepts existing unreleased/non-winning AI shorts, so you can cross-submit your January Chroma/Flick film.",
        "tags": ["AI Film", "No Code", "Global"],
    },
    {
        "id": "devpost_developerweek_2027",
        "title": "DeveloperWeek 2027 Hackathon",
        "organizer": "DevNetwork",
        "platform": "Devpost",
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
        "brief": "Co-located global online challenge hackathon alongside DeveloperWeek 2027 featuring multiple enterprise sponsor API challenges.",
        "recommended_stack": "Cursor + Next.js + Sponsor API + Fast Demo Video",
        "strategy": "Always inspect which sponsor challenge has the fewest Devpost participants 48 hours before deadline and stack 1-2 compatible tracks.",
        "tags": ["DevNetwork", "Devpost", "API Tracks"],
    },
    {
        "id": "zindi_green_rising_2027",
        "title": "Green Rising Methane Innovation Challenge",
        "organizer": "Zindi",
        "platform": "Zindi",
        "prize_pool": "$10,000 USD Cash",
        "prize_usd": 10000,
        "prize_type": "cash",
        "prize_badge": "$10,000 Pure USD Cash Pool",
        "non_cash_perks": ["Climate AI Data Track", "Open Globally to All"],
        "deadline_iso": "2027-02-14T12:00:00Z",
        "deadline_display": "Feb 14, 2027 (05:30 PM IST)",
        "url": "https://zindi.africa/competitions/green-rising-methane-innovation-challenge",
        "eligibility": "Open to All Worldwide & India (Online, Free)",
        "vibe_coder_score": "88% Vibe-Coded Python Pipeline Fit",
        "brief": "Build an open-source AI/ML solution detecting and modeling methane emissions for climate impact on Zindi.",
        "recommended_stack": "Cursor + Python + Colab/Kaggle Free GPU + LightGBM/Vision",
        "strategy": "Use Cursor to rapidly build clean feature-engineering and ensemble baselines on free Kaggle GPUs.",
        "tags": ["Zindi", "Climate AI", "$10K Cash"],
    },
    {
        "id": "edf_ai_vibecoding_2027",
        "title": "AI Vibecoding Hackathon 2027",
        "organizer": "Endangered Developers Foundation x Cohortea",
        "platform": "Internshala / Global",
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
        "strategy": "Built specifically for your workflow: judges score practical problem solving, polish, and how effectively you leverage AI tools.",
        "tags": ["Vibe Coding", "$5K Cash", "Global Online"],
    },
    {
        "id": "kaggle_deepmind_garc",
        "title": "Generalist Gaming Agent (GARC / DeepMind)",
        "organizer": "Google DeepMind x Princeton x Kaggle",
        "platform": "Kaggle / Google",
        "prize_pool": "$50,000 Cash Pool",
        "prize_usd": 50000,
        "prize_type": "cash",
        "prize_badge": "$50,000 Cash ($16K / $12K / $9K / $7K / $6K)",
        "non_cash_perks": ["Google DeepMind + Princeton Co-Hosted", "5 Paid Cash Places"],
        "deadline_iso": "2027-02-23T23:59:59Z",
        "deadline_display": "Feb 24, 2027 (05:29 AM IST)",
        "url": "https://generalistgaming.org/competition/",
        "eligibility": "Global & India Open (Online, Free)",
        "vibe_coder_score": "89% Python Agent Loop Fit",
        "brief": "Design a generalist game-playing agent that adapts quickly across diverse unseen games (sponsored by Kaggle & Google DeepMind).",
        "recommended_stack": "Cursor + Python + Heuristic/MCTS + LLM Planning Starter",
        "strategy": "Even placing 4th or 5th pays $6,000-$7,000 plus a Google DeepMind + Princeton credential on your CV.",
        "tags": ["Google DeepMind", "Princeton", "Game AI"],
    },
    {
        "id": "hacknation_8_global",
        "title": "Hack-Nation 8th Global AI Hackathon",
        "organizer": "Hack-Nation x HN12 Ventures",
        "platform": "AI Labs / Hack-Nation",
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
        "strategy": "Apply immediately because applications review in rolling batches. Dual path: venture check OR direct recruiting bypass into OpenAI/Databricks.",
        "tags": ["YC Alumni", "OpenAI Judges", "Recruiting Fast-Track"],
    },
    {
        "id": "hackernoon_decentralize_ai_r2",
        "title": "Decentralize AI Hackathon (Round 2)",
        "organizer": "HackerNoon x Nosana",
        "platform": "HackerNoon",
        "prize_pool": "$51,750+ Cash + $35K Compute",
        "prize_usd": 51750,
        "prize_type": "ai_subs",
        "prize_badge": "$51,750+ Cash + $35K Credits ($70 Instant Nosana)",
        "non_cash_perks": ["$70 Instant Nosana GPU Credits (First 500)", "Blog Post Architecture Entries Accepted", "Multiple Submissions Allowed"],
        "deadline_iso": "2027-02-27T23:59:59Z",
        "deadline_display": "Feb 27, 2027 (05:29 AM IST Feb 28)",
        "url": "https://decentralizeai.tech/",
        "eligibility": "Global & India Open (100% Online, Free)",
        "vibe_coder_score": "99% Writing + Vibe Prototype Fit",
        "brief": "Publish architecture essays & decentralized AI demos on HackerNoon (Round 2: Dec 2026-Mar 2027). Even concept-stage technical writeups qualify.",
        "recommended_stack": "Claude Writing/Architecture + Nosana Free Credits + Demo Repo",
        "strategy": "Unique fit: technical clarity & readership win here! Claim the $70 Nosana credits and submit multiple deep-dive builds across Round 2.",
        "tags": ["HackerNoon", "GPU Credits", "Writing + Build"],
    },
    {
        "id": "apple_swift_student_2027",
        "title": "Apple Swift Student Challenge 2027",
        "organizer": "Apple",
        "platform": "Apple Developer",
        "prize_pool": "WWDC Cupertino Trip + Apple Gear",
        "prize_usd": 8000,
        "prize_type": "fast_track",
        "prize_badge": "All-Expenses WWDC Trip (Distinguished) + Apple Gear + Dev Program",
        "non_cash_perks": ["Distinguished Winners Invited to Apple Park Cupertino (WWDC)", "Apple Developer Program Membership + Exclusive Apple Gear", "Elite Resume Anchor"],
        "deadline_iso": "2027-02-28T23:59:59Z",
        "deadline_display": "Feb 28, 2027 (Submissions Open Feb 8-28)",
        "url": "https://developer.apple.com/swift-student-challenge/",
        "eligibility": "Global & India College Students (100% Online, Free)",
        "vibe_coder_score": "95% Vibe-Coded SwiftUI Playground Fit",
        "brief": "Build an interactive 3-minute Swift Playground / Xcode app experience on macOS/iOS showcasing creativity, accessibility, and storytelling.",
        "recommended_stack": "Your MacBook + Xcode / Swift Playgrounds + Claude/Cursor SwiftUI",
        "strategy": "You already have a MacBook! Claude writes clean SwiftUI Playgrounds effortlessly, and Apple's judges heavily reward interactive storytelling, design taste, and social impact.",
        "tags": ["Apple", "WWDC Trip", "Student Only", "Resume Gold"],
    },
    {
        "id": "devpost_build_beyond_2027",
        "title": "Build Beyond Hackathon 2027",
        "organizer": "Build Beyond",
        "platform": "Devpost",
        "prize_pool": "$5,000 Cash",
        "prize_usd": 5000,
        "prize_type": "cash",
        "prize_badge": "$5,000 Pure Cash Grand Prize",
        "non_cash_perks": ["No Specific Tech Lock-In", "Open Product Execution"],
        "deadline_iso": "2027-03-15T22:00:00Z",
        "deadline_display": "Mar 16, 2027 (03:30 AM IST)",
        "url": "https://build-beyond.devpost.com/",
        "eligibility": "Global & India Open (100% Online, Free)",
        "vibe_coder_score": "100% Vibe Coder Fit",
        "brief": "Two-week March sprint focused on identifying a real human problem and launching a polished, usable AI or web solution (no prior specialization required).",
        "recommended_stack": "Next.js + Claude Code + Supabase + Clean UX",
        "strategy": "Ideal post-January sprint target. Emphasize real user traction and crisp walkthrough storytelling.",
        "tags": ["Open Theme", "Devpost", "Product"],
    },
    {
        "id": "devpost_machine_age_2027",
        "title": "MACHINE AGE: 90-Day Global AI Challenge",
        "organizer": "Paramam",
        "platform": "Devpost",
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
        "brief": "90-day global AI building competition (Jan 1 - Mar 31, 2027) rewarding bold shipped AI products and agent systems.",
        "recommended_stack": "Cursor / Claude Code + Next.js + Multi-Agent AI Stack",
        "strategy": "Long horizon lets you polish your best multi-week AI product instead of rushing a 48-hour prototype.",
        "tags": ["90-Day Sprint", "AI SaaS", "Devpost"],
    },
    {
        "id": "devpost_devweek_ny_2027",
        "title": "DeveloperWeek New York 2027 Hackathon",
        "organizer": "DevNetwork",
        "platform": "Devpost",
        "prize_pool": "$12,500 Value + Sponsor Cash",
        "prize_usd": 12500,
        "prize_type": "cash",
        "prize_badge": "$12,500 Overall Package + Enterprise Sponsor Tracks",
        "non_cash_perks": ["Dedicated Global Online Track (May 31 - Jun 17)", "Multiple Enterprise API Challenges"],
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
        "tags": ["DevNetwork", "Devpost", "API + AI", "Hardware"],
    },
]

# Keywords that disqualify scraped entries from Garv's profile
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
    if "kaggle.com/" in u:
        return "kg:" + u.split("/")[-1].split("?")[0]
    if "zindi.africa/competitions/" in u:
        return "zn:" + u.split("competitions/")[-1].split("?")[0]
    if "dorahacks.io/hackathon/" in u:
        return "dh:" + u.split("hackathon/")[-1].split("/")[0]
    if "worldwideagenticweb.org" in u:
        return "dp:cognizant-agenticweb"
    if "luma.com/9j6zoc6n" in u or "hack-nation.ai" in u:
        return "hn:hacknation8"
    if "zero-to-sglang" in u:
        return "sglang:2027"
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


def fetch_devpost_hackathons(min_prize=5000, max_pages=8):
    """Scrape live open + upcoming online Devpost hackathons across multiple pages."""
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

                    # Inspect live Devpost page for hidden voucher inflation or high-school restrictions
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
                        "strategy": "Verify official /rules tab for any credit-only prize breakdown before starting, then ship a working UI + short video demo.",
                        "tags": (themes[:2] if themes else ["AI", "Online"]) + ["Devpost Live"],
                    })
            except Exception as e:
                print(f"[!] Devpost page {status} p{page} warning: {e}")
                break
    return harvested


def fetch_yatslist_hackathons(cutoff_utc: datetime):
    """Fetch open worldwide online hackathons from YatsList public JSON feed (corrected schema)."""
    harvested = []
    try:
        raw = _http_get("https://yatslist.com/hackathons.json", timeout=15)
        data = json.loads(raw)
        items = data.get("hackathons", []) if isinstance(data, dict) else data
        for item in items:
            fmt = str(item.get("format") or item.get("mode") or "").lower()
            # Keep strictly online (avoid offline-only or local city hybrid traps)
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

            # Clean em-dashes from scraped descriptions
            title = title.replace("\u2014", "-").replace("\u2013", "-")
            prize_str = prize_str.replace("\u2014", "-").replace("\u2013", "-")
            desc = desc.replace("\u2014", "-").replace("\u2013", "-")

            harvested.append({
                "id": f"yl_{item.get('id') or abs(hash(url)) % 1000000}",
                "title": title[:110],
                "organizer": item.get("source") or "Verified Global Host",
                "platform": "Global Hub (YatsList)",
                "prize_pool": (prize_str[:46] + "...") if len(prize_str) > 48 else (prize_str or f"${prize_usd:,}"),
                "prize_usd": prize_usd,
                "prize_type": "gadgets" if any(g in blob for g in ("mac", "iphone", "ps5", "gpu", "seeker", "vision pro", "dgx")) else ("ai_subs" if any(a in blob for a in ("claude", "cursor", "credits", "api plan")) else "cash"),
                "prize_badge": prize_str[:90] or f"${prize_usd:,} Verified Pool",
                "non_cash_perks": ["Discovered via Global Aggregator", "100% Online Entry"],
                "deadline_iso": dt_end.strftime("%Y-%m-%dT%H:%M:%SZ"),
                "deadline_display": dt_end.strftime("%b %d, %Y"),
                "url": url,
                "eligibility": "Global Online (Verify Local Eligibility)",
                "vibe_coder_score": "90% Vibe Coder Fit (Live Harvest)",
                "brief": desc[:260] or f"Live online competition: {title}.",
                "recommended_stack": "Cursor / Claude Code + Next.js / Python",
                "strategy": "Check official page rules for exact track requirements and team limits, then build fast around a crisp demo.",
                "tags": ["Online", "Global", "Live Harvest"],
            })
    except Exception as e:
        print(f"[!] YatsList harvest warning: {e}")
    return harvested


def fetch_zindi_competitions(cutoff_utc: datetime):
    """Fetch open high-prize global AI competitions from Zindi public API."""
    harvested = []
    try:
        raw = _http_get("https://api.zindi.africa/v1/competitions?page=0&per_page=20&active=1", timeout=12)
        items = json.loads(raw).get("data", [])
        for c in items:
            if c.get("secret_code_required") or c.get("is_access_restricted"):
                continue
            dt_end = _parse_deadline_iso(c.get("end_time") or "")
            if not dt_end or dt_end <= cutoff_utc:
                continue
            reward = str(c.get("reward") or "")
            title = str(c.get("title") or "").strip()
            slug = str(c.get("id") or "").strip()
            if not slug:
                continue
            url = f"https://zindi.africa/competitions/{slug}"
            blob = f"{title} {reward}".lower()
            if any(bad in blob for bad in EXCLUDED_KEYWORDS):
                continue

            nums = re.findall(r"[\d\s,]+", reward)
            val = int(re.sub(r"[^\d]", "", nums[0])) if nums and re.sub(r"[^\d]", "", nums[0]) else 0
            prize_usd = int(val * 1.06) if ("€" in reward or "eur" in blob) else (val if ("$" in reward or "usd" in blob) else 0)
            if prize_usd < 5000:
                continue

            harvested.append({
                "id": f"zindi_{slug[:24]}",
                "title": title,
                "organizer": "Zindi",
                "platform": "Zindi",
                "prize_pool": reward,
                "prize_usd": prize_usd,
                "prize_type": "cash",
                "prize_badge": f"{reward} Global AI Competition",
                "non_cash_perks": ["Open Globally to All", "Free Online Entry"],
                "deadline_iso": dt_end.strftime("%Y-%m-%dT%H:%M:%SZ"),
                "deadline_display": dt_end.strftime("%b %d, %Y"),
                "url": url,
                "eligibility": "Global & India Open (Online, Free)",
                "vibe_coder_score": "88% Vibe-Coded Python Pipeline Fit",
                "brief": f"Zindi AI competition: {title}. Reward: {reward}.",
                "recommended_stack": "Cursor + Python + Colab / Kaggle Free GPUs",
                "strategy": "Use Cursor to rapidly build and validate open-source pipelines on free cloud GPUs.",
                "tags": ["Zindi", "AI Competition", "Live Harvest"],
            })
    except Exception as e:
        print(f"[!] Zindi harvest warning: {e}")
    return harvested


def fetch_unstop_hackathons(cutoff_utc: datetime):
    """Fetch open free online high-prize hackathons from Unstop API."""
    harvested = []
    try:
        for page in (1, 2):
            raw = _http_get(
                f"https://unstop.com/api/public/opportunity/search-result?opportunity=hackathons&per_page=30&oppstatus=open&page={page}",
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
                    "prize_pool": f"${total_cash:,} Est. Pool",
                    "prize_usd": total_cash,
                    "prize_type": "fast_track" if perks else "cash",
                    "prize_badge": f"${total_cash:,} Prize Pool" + (" + PPI" if perks else ""),
                    "non_cash_perks": perks[:2] or ["India College Students Open", "100% Online"],
                    "deadline_iso": dt_end.strftime("%Y-%m-%dT%H:%M:%SZ"),
                    "deadline_display": dt_end.strftime("%b %d, %Y"),
                    "url": url,
                    "eligibility": "India Students Open (100% Online, Free)",
                    "vibe_coder_score": "94% Product + AI Fit",
                    "brief": f"Unstop online competition by {(it.get('organisation') or {}).get('name') or 'Partner'}: {title}.",
                    "recommended_stack": "Next.js + Claude/Gemini API + Crisp Pitch Deck",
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
    print("[*] Starting Multi-Platform Hackathon & AI Build Competition Scout (>24h cutoff)...")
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
    zn_added = sum(1 for x in fetch_zindi_competitions(cutoff_utc) if _add(x))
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
        f"(curated={curated_count}, devpost_new={dp_added}, yatslist_new={yl_added}, zindi_new={zn_added}, unstop_new={un_added})."
    )
    return combined


if __name__ == "__main__":
    scout_all_hackathons()
