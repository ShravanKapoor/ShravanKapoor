<div align="center">

<img src="assets/hero.svg" width="100%" alt="Shravan Kapoor — AI Business Analyst"/>

<br/>

<a href="#-boot-log"><code>⌁ boot log</code></a>&nbsp;
<a href="#-mission-control"><code>◉ mission control</code></a>&nbsp;
<a href="#-choose-your-path"><code>⧉ choose your path</code></a>&nbsp;
<a href="#-missions"><code>✦ missions</code></a>&nbsp;
<a href="#-neural-map"><code>◎ neural map</code></a>&nbsp;
<a href="#-contribution-galaxy"><code>✧ galaxy</code></a>&nbsp;
<a href="#-leave-a-signal"><code>📡 signal</code></a>

<br/><br/>

<a href="https://portfolio-shravankapoor1-5863.vercel.app"><img src="https://img.shields.io/badge/PORTFOLIO-0b1726?style=for-the-badge&logo=vercel&logoColor=22d3ee"/></a>
<a href="https://www.linkedin.com/in/shravan-kapoor-b2b78a273/"><img src="https://img.shields.io/badge/LINKEDIN-0b1726?style=for-the-badge&logo=linkedin&logoColor=22d3ee"/></a>
<a href="mailto:shravankapoor1@gmail.com"><img src="https://img.shields.io/badge/EMAIL-0b1726?style=for-the-badge&logo=gmail&logoColor=22d3ee"/></a>
<a href="https://github.com/ShravanKapoor/ShravanKapoor/issues/new?title=signal%3A+hello+from+my+profile&body=Just+submit+%E2%80%94+your+username+goes+into+the+Signal+Log.+Nothing+else+you+write+here+is+published."><img src="https://img.shields.io/badge/LEAVE_A_SIGNAL-a78bfa?style=for-the-badge&logo=github&logoColor=0b1726"/></a>

</div>

---

## ⌁ Boot log

> What I actually do, written as diffs — the old way in red, what I build instead in green.

```diff
- reading 200-page regulations by hand to check one product
+ a RAG pipeline + rule engine that flags compliance gaps and explains why

- copy-pasting leads into spreadsheets and chasing replies manually
+ n8n workflows that research, personalise, follow up and classify replies

- tailoring the same resume by hand for every job post
+ a LangGraph agent that researches the company and writes the .docx for you

- "it works on my machine"
+ ISTQB-style test cases before anything ships

- dashboards nobody opens
+ risk scores and insights stakeholders actually decide with
```

```yaml
now:        AI SDE Intern @ Odin AI            # recruitment + lead-gen automation
before:     AI Full Stack Intern @ Sensation   # compliance rule engine + risk dashboard
            MERN Stack Intern @ Sensation
studied:    MCA, Chitkara University (2024–26) · BCA, GGSIPU (2021–24)
certified:  ISTQB Foundation Level
base:       New Delhi, India
seeking:    AI Business Analyst · AI Data Analyst · Product Analyst — Delhi NCR
```

---

## ◉ Mission control

<img src="assets/mission-control.svg" width="100%" alt="Mission control: a live feed of what I shipped recently, what I'm focused on now, and visitor signals"/>

<sub>⚙️ No third-party widgets: this panel is drawn by <a href="scripts/generate.py">my own Python script</a> and refreshed every morning by <a href=".github/workflows/refresh.yml">a GitHub Action</a>.</sub>

---

## ⧉ Choose your path

<details>
<summary><b>🧑‍💼 &nbsp;I'm hiring — give me the 30-second version</b></summary>

<br/>

| | |
|---|---|
| **Role I want** | AI Business Analyst / AI Data Analyst / Product Analyst, Delhi NCR |
| **What I bring** | I turn business and compliance requirements into precise rules, workflows and dashboards — then use AI to make the process faster |
| **Proof** | Built a compliance engine that scores products against regulatory controls with written reasoning ([code](https://github.com/ShravanKapoor/Compliance-Analysis-Backend)); designing lead-gen and recruitment automation at Odin AI |
| **Tools** | SQL · Power BI · Excel · Python · n8n · RAG · LangGraph · React / Node |
| **Quality bar** | ISTQB certified — I write test cases, not just features |
| **Talk to me** | [LinkedIn](https://www.linkedin.com/in/shravan-kapoor-b2b78a273/) · [Email](mailto:shravankapoor1@gmail.com) |

</details>

<details>
<summary><b>🧑‍💻 &nbsp;I'm a developer — show me the engineering</b></summary>

<br/>

How my compliance engine decides whether a product passes:

```mermaid
flowchart LR
    P["Product + evidence"] --> A["Which frameworks apply?"]
    A --> E["Chunk + embed evidence"]
    Q[("Qdrant: cached control vectors")] --> M
    E --> M["Match each control to evidence"]
    M --> J{"Assess"}
    J -- "LLM available" --> C["Claude: status + rationale + fix"]
    J -- "no key" --> S["Similarity check → under_review"]
    C --> R["Risk-weighted score + gaps"]
    S --> R
```

**Worth reading:**
- [`scoring.js`](https://github.com/ShravanKapoor/Compliance-Analysis-Backend/blob/main/backend/services/compliance/scoring.js) — risk-weighted scoring; a similarity-only run can never be marked compliant
- [`vector_store.py`](https://github.com/ShravanKapoor/rag-qa-system/blob/main/rag-qa-system/vector_store.py) — RAG retrieval with FAISS, built without LangChain
- [`generate.py`](scripts/generate.py) — the script that draws Mission Control and the galaxy on this page

</details>

<details>
<summary><b>🛸 &nbsp;I'm just exploring — surprise me</b></summary>

<br/>

- 🎨 You can **play my game right now**: [Skribblay](https://skribblay-you.onrender.com/) is a real-time draw-and-guess game. Grab a friend; it starts when two people join (give it ~50 s to wake up).
- ✨ Every star in the [galaxy](#-contribution-galaxy) below is a real day of my GitHub activity. The brighter the star, the busier the day.
- 📡 There's a working guestbook on this page. [Leave a signal](#-leave-a-signal) and your username appears in Mission Control.
- 🧪 This whole page has **zero JavaScript**: everything that moves is an SVG animation.

</details>

---

## ✦ Missions

<table>
<tr>
<td width="50%" valign="top">

**🥗 Health.AI** &nbsp;`🟢 LIVE` `🛠️ IN BUILD`<br/>
Calorie-first health app: onboarding works out your daily calorie and macro targets, then a personal dashboard tracks them.<br/>
<sub>Next.js · TypeScript · Supabase</sub><br/>
[▶ Open app](https://health-ai-chi-six.vercel.app) · [Code](https://github.com/ShravanKapoor/Health-ai)

</td>
<td width="50%" valign="top">

**🛡️ Compliance Analysis** &nbsp;`📦 SHIPPED` `✅ CI`<br/>
Scores a product against regulatory frameworks; flags gaps worst-first with the evidence and reasoning for each control.<br/>
<sub>Node · Express · MongoDB · Qdrant · Hugging Face · Claude</sub><br/>
[Code](https://github.com/ShravanKapoor/Compliance-Analysis-Backend)

</td>
</tr>
<tr>
<td width="50%" valign="top">

**🤖 AI Lead-Gen & Outreach** &nbsp;`🏢 ODIN AI`<br/>
Workflows that research leads, personalise outreach, follow up, and classify replies so the pipeline stays actionable.<br/>
<sub>n8n · LLMs · workflow design</sub><br/>
<sub>Internship work — private</sub>

</td>
<td width="50%" valign="top">

**📄 Resume Tailor Agent** &nbsp;`📦 SHIPPED`<br/>
Multi-agent workflow: reads a job post, researches the company on the web, outputs a tailored resume and cover letter.<br/>
<sub>Python · LangGraph</sub><br/>
[Code](https://github.com/ShravanKapoor/resume-tailor)

</td>
</tr>
<tr>
<td width="50%" valign="top">

**🔎 RAG Q&A System** &nbsp;`📦 SHIPPED`<br/>
Answers questions only from your document, shows its sources, and says so when the answer isn't there.<br/>
<sub>Python · FAISS · Sentence-Transformers · Groq</sub><br/>
[Code](https://github.com/ShravanKapoor/rag-qa-system)

</td>
<td width="50%" valign="top">

**🎨 Skribblay** &nbsp;`🟢 LIVE`<br/>
Real-time multiplayer draw-and-guess: turns, 60-second timer, chat guessing and live scores.<br/>
<sub>React · Node · Socket.IO</sub><br/>
[▶ Play](https://skribblay-you.onrender.com/) · [Code](https://github.com/ShravanKapoor/skribble-clone)

</td>
</tr>
</table>

---

## ◎ Neural map

```mermaid
mindmap
  root((Shravan))
    Analysis
      Requirements to rules
      SQL
      Power BI
      Excel
      Stakeholder reporting
    AI
      RAG pipelines
      LangGraph agents
      Qdrant and FAISS
      Prompt design
    Automation
      n8n workflows
      Lead gen and outreach
      Recruitment flows
    Build
      Next.js and React
      Node and Express
      MongoDB and Supabase
    Quality
      ISTQB
      Test case design
      UAT
```

<div align="center">
<img src="https://skillicons.dev/icons?i=python,java,js,ts,react,nextjs,nodejs,express,mongodb,supabase,tailwind,git,postman,vscode&perline=14&theme=dark"/>
</div>

---

## ✧ Contribution galaxy

<img src="assets/galaxy.svg" width="100%" alt="The last year of contributions drawn as a star field"/>

<sub>One star per day of the last year; brightness is how much I shipped that day. A line connects each week's busiest day. Redrawn daily.</sub>

---

## 📡 Leave a signal

Passing through? **[Click here to leave a signal](https://github.com/ShravanKapoor/ShravanKapoor/issues/new?title=signal%3A+hello+from+my+profile&body=Just+submit+%E2%80%94+your+username+goes+into+the+Signal+Log.+Nothing+else+you+write+here+is+published.)** and press **Submit**.
A GitHub Action adds your username to the **Signal Log** in [Mission Control](#-mission-control), replies to thank you and closes the issue. Only your username is shown — never the text you write.

---

<details>
<summary><b>⏭️ Next missions</b></summary>

<br/>

- [ ] Health.AI — meal logging and weekly progress insights
- [ ] An "ask my portfolio" AI assistant over my projects and experience
- [ ] Automatic evaluation for my RAG pipeline (retrieval hit-rate, answer accuracy)
- [ ] Private rooms and hints in Skribblay

</details>

<div align="center">
<sub>◉ hand-built with SVG, Python and GitHub Actions · transmission ends · © Shravan Kapoor</sub>
</div>
