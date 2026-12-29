<picture>
  <source media="(prefers-reduced-motion: reduce) and (prefers-color-scheme: dark)" srcset="./assets/hero/ai-engine-dark.png">
  <source media="(prefers-reduced-motion: reduce)" srcset="./assets/hero/ai-engine-light.png">
  <source media="(prefers-color-scheme: dark)" srcset="./assets/hero/ai-engine-loop-dark.gif">
  <img alt="Prithwiraj Das. A 3D machine turns beside the name: a glowing core inside a glass shell, ten modules on an inner track passing through an orange gate, and 23 small nodes on an outer orbit." src="./assets/hero/ai-engine-loop-light.gif" width="100%">
</picture>

# AI systems with a plan, a limit and an off switch.

**AI Full-Stack Engineer** at Toshi Consulting Services. I build multi-agent platforms, the APIs behind them, and the screens people use to stay in control of them.

**[Portfolio](https://www.devprithwiraj.in/)** &nbsp;·&nbsp; **[LinkedIn](https://www.linkedin.com/in/prithwiraj-das-953407266/)** &nbsp;·&nbsp; **[Email](mailto:prithwirajdas84@gmail.com)** &nbsp;·&nbsp; **[All repositories](https://github.com/prithwiraj84?tab=repositories)**

## About

I work across the whole of an AI product: the orchestration graph, the API, the database, and the button that approves or stops a run. At Toshi, since May 2026, that has meant FastAPI and Next.js applications on PostgreSQL, using models from Groq, OpenAI and Anthropic.

The part I care about most comes after the demo. What does an agent do when its provider throttles it, when it starts to loop, or when it is about to publish something nobody has read?

<sub>Self-reported totals from professional work, not GitHub data: 12+ AI-powered applications, systems serving 5K+ users, 50,000+ API requests processed, 25+ REST APIs optimized, 99.9% uptime.</sub>

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="./assets/graphics/divider-dark.svg">
  <img alt="" src="./assets/graphics/divider-light.svg" width="100%">
</picture>

## Currently building

<a href="https://delhi-ncr-lst.devprithwiraj.in/">
<picture>
  <source media="(prefers-color-scheme: dark)" srcset="./assets/projects/heat-atlas-dark.png">
  <img alt="Delhi NCR Heat Atlas. A 3D map of the region made of thousands of columns, low and green in the cool areas, tall and orange in the hot ones." src="./assets/projects/heat-atlas-light.png" width="100%">
</picture>
</a>

### Delhi NCR Heat Atlas

How hot is Delhi NCR getting, and why? The atlas maps land surface temperature across 55,150 km², by day and by night, from 1990 to 2025. It then projects the region to 2050 under three climate scenarios.

The model has to explain itself. Each 1 km cell comes with a SHAP breakdown showing how much built-up land, vegetation or soil moisture pushed its temperature up or down. Accuracy is measured on 20 km blocks the model never saw: R² 0.94 by day and a weaker 0.72 at night. The site publishes both.

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="./assets/graphics/heat-atlas-pipeline-dark.svg">
  <img alt="Pipeline in four steps. Observe with Landsat by day and MODIS by night. Learn with XGBoost on 47 features. Explain with TreeSHAP, cell by cell. Project with CMIP6 to 2050." src="./assets/graphics/heat-atlas-pipeline-light.svg" width="100%">
</picture>

`Python` `XGBoost` `SHAP` `Google Earth Engine` `Next.js` `React` `deck.gl` `MapLibre`

**[Open the atlas](https://delhi-ncr-lst.devprithwiraj.in/)** &nbsp;·&nbsp; **[Source](https://github.com/prithwiraj84/Delhi-NCR-Land-Surface-Temperature)**

<sub>The columns in the picture are data: their heights and colors follow the project's own 2025 daytime temperatures.</sub>

## Featured projects

<a href="https://github.com/prithwiraj84/Omnivra-AI---Multi-Agent-AI-Platform-">
<picture>
  <source media="(prefers-color-scheme: dark)" srcset="./assets/projects/omnivra-dark.png">
  <img alt="Omnivra. A machine on a rail with five stations: a glowing planner, a counter ring, a block of ten modules, a closed shutter with a green job waiting in front of it, and a tray of finished work." src="./assets/projects/omnivra-light.png" width="100%">
</picture>
</a>

### Omnivra

A multi-agent platform organized like a company. A CEO agent plans the task and delegates it across a roster of 23 agents in 10 departments, while a dashboard streams the run live.

- **It waits for a person.** Tasks that publish, deploy, export or release pause mid-run until someone approves, rejects, retries or rolls back.
- **It cannot loop forever.** A guard node counts recursion and ends any run that passes the limit, three by default.
- **It survives throttling.** API keys rotate on rate limits, and text agents switch provider when their own is exhausted.

`Python` `FastAPI` `LangGraph` `React` `TypeScript` `Supabase` `pgvector` `WebSockets` `Docker`

**[Live](https://multi-agent-ai.devprithwiraj.in/)** &nbsp;·&nbsp; **[Source](https://github.com/prithwiraj84/Omnivra-AI---Multi-Agent-AI-Platform-)**

<br>

<a href="https://github.com/prithwiraj84/AI-Humanizer-Pro">
<picture>
  <source media="(prefers-color-scheme: dark)" srcset="./assets/projects/humanizer-dark.png">
  <img alt="AI Humanizer Pro. A tray of metal printing type that spells SAY IT LIKE A PERSON, with the word PERSON lifted out in lime." src="./assets/projects/humanizer-light.png" width="100%">
</picture>
</a>

### AI Humanizer Pro

A writing editor and paid REST API. It rewrites stiff drafts in one of five tones and highlights every word it changed, so the writer keeps the final say.

- **Its checkers run in-house.** AI detection, grammar and plagiarism checks all run on the app's own server, with no outside service.
- **It is a complete product.** It has API keys, quotas, Razorpay billing with regional prices, and PDF invoices.
- **It reports its own errors.** The README gives blind-review counts of changed meanings, and says plainly that rewriting does not get text past AI detectors.

`Python` `Flask` `PostgreSQL` `spaCy` `CTranslate2` `JavaScript` `Docker`

**[Live](https://noai.devprithwiraj.in/)** &nbsp;·&nbsp; **[Source](https://github.com/prithwiraj84/AI-Humanizer-Pro)**

<br>

<a href="https://github.com/prithwiraj84/Wireless-NAS-File-Sharing-server">
<picture>
  <source media="(prefers-color-scheme: dark)" srcset="./assets/projects/esp32-nas-dark.png">
  <img alt="ESP32 Wireless NAS. An open enclosure holding an ESP32 board wired to a microSD module, with lime Wi-Fi arcs above the antenna and three lamps on the front." src="./assets/projects/esp32-nas-light.png" width="100%">
</picture>
</a>

### ESP32 Wireless NAS

A file server that needs no router and no internet. The ESP32 opens its own Wi-Fi network and serves files from a microSD card to any browser.

- **Three roles, enforced on the chip.** Admins manage the device, users share files, viewers can only browse and download.
- **It resists guessing.** Five failed logins within five minutes block an IP address, and admins can ban one by hand.
- **It keeps a record.** The console shows the last 100 events and who caused them.

`C++` `Arduino` `ESP32` `SPI` `HTML`

**[Source](https://github.com/prithwiraj84/Wireless-NAS-File-Sharing-server)**

### Also worth opening

- **[Qwen 27B on Kaggle](https://github.com/prithwiraj84/Qwen-3.8-27B-Kaggle-2xT4-Continue-extension)** runs a coding model on two free T4 GPUs and connects it to VS Code. A small relay keeps the tunnel from dropping long generations.
- **[Multi-Temporal LULC](https://github.com/prithwiraj84/A-Multi-Temporal-lulc-map-monitoring-system)** maps land cover from 1995 to 2025 in Google Earth Engine and simulates it to 2050. There is a [live app](https://elite-thunder-468215-t4.projects.earthengine.app/view/amulti-temporallulcmapmonitoringsystem).
- **[UltraSecure Archiver](https://github.com/prithwiraj84/UltraSecure-Archiver)** races four compression algorithms on the same file, keeps the smallest result and encrypts it with AES-256-GCM.

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="./assets/graphics/divider-dark.svg">
  <img alt="" src="./assets/graphics/divider-light.svg" width="100%">
</picture>

## What I can do, and where to check

- **Agent orchestration** with approval gates, limits and memory: [Omnivra](https://github.com/prithwiraj84/Omnivra-AI---Multi-Agent-AI-Platform-)
- **Backends for AI products**, including auth, API keys, quotas and billing: [AI Humanizer Pro](https://github.com/prithwiraj84/AI-Humanizer-Pro)
- **Explainable machine learning** on satellite data: [Heat Atlas](https://github.com/prithwiraj84/Delhi-NCR-Land-Surface-Temperature)
- **Web interfaces**, up to real-time 3D: [my portfolio](https://github.com/prithwiraj84/Portfolio-Website)
- **Software close to the hardware:** [ESP32 NAS](https://github.com/prithwiraj84/Wireless-NAS-File-Sharing-server)

## Stack

Everything with an icon is in use in the public repositories above.

**Languages** &nbsp; Python, TypeScript, JavaScript, C++<br>
<img alt="" src="./assets/icons/languages.svg" height="40">

**Interface** &nbsp; React, Next.js, Tailwind CSS, Three.js, Vite<br>
<img alt="" src="./assets/icons/interface.svg" height="40">

**Backend and data** &nbsp; FastAPI, Flask, PostgreSQL, Supabase, SQLite<br>
<img alt="" src="./assets/icons/backend.svg" height="40">

**AI** &nbsp; LangGraph, Gemini, OpenRouter, Hugging Face, plus Groq, XGBoost and spaCy<br>
<img alt="" src="./assets/icons/ai.svg" height="40">

**Platform and devices** &nbsp; Docker, GitHub Actions, Google Earth Engine, ESP32<br>
<img alt="" src="./assets/icons/platform.svg" height="40">

<sub>Also used at work or in coursework: Node.js, OpenAI and Anthropic APIs, AWS, Oracle Cloud, Java, C, Power BI, Excel.</sub>

## Activity

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="https://raw.githubusercontent.com/prithwiraj84/prithwiraj84/output/stats-dark.svg">
  <img alt="Contributions per week over the last year, and code by language across public repositories. Redrawn daily from the GitHub API." src="https://raw.githubusercontent.com/prithwiraj84/prithwiraj84/output/stats-light.svg" width="100%">
</picture>

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="https://raw.githubusercontent.com/prithwiraj84/prithwiraj84/output/github-snake-dark.svg">
  <img alt="A snake eating its way through the contribution calendar." src="https://raw.githubusercontent.com/prithwiraj84/prithwiraj84/output/github-snake.svg" width="100%">
</picture>

## Education and certificates

**B.Tech, Computer Science**, with a minor in Cybersecurity. University of Engineering and Management, Jaipur, 2023 to present.

- Python for Data Science, NPTEL (Elite + Silver)
- The Joy of Computing Using Python, NPTEL (Elite)
- Smart Manufacturing and Industry 4.0, IITD–AIA Foundation

## Contact

If you are building agents that people need to trust, write to **[prithwirajdas84@gmail.com](mailto:prithwirajdas84@gmail.com)** or find me on **[LinkedIn](https://www.linkedin.com/in/prithwiraj-das-953407266/)**.

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="./assets/graphics/footer-dark.svg">
  <img alt="A switch in the off position. Run complete. Waiting for human approval." src="./assets/graphics/footer-light.svg" width="100%">
</picture>

<sub>Every 3D object here was modeled for this page in Blender. [How it was made](./README-ASSETS.md).</sub>
