# References & attribution

Single consolidated source of attribution for the CodingTutor project. Every external source we read, cite, digest, or
build on is listed here with a full citation and its licensing / redistribution status. Referenced from `README.md`.

**Attribution is a hard requirement for this project.** Anything that informs the tutor's design should be traceable to a
source here. Our own writing (notes, digests, code) cites sources by the short key in the leftmost column or by a
descriptive phrase (per the "scoped IDs need source context" convention — never leave a bare key undecodable).

**Citation keys and quoting (from 2026-12-21).** Keys follow Author[s]-year: one author `[Kapur-2008]`, two authors
`[Weintrop-Wilensky-2019]`, three or more `[Kosmyna-etal-2025]`, an organization `[Anthropic-2025]`, a repeated key gets `a`/`b`.
Link-only references (§ 3) and internal works (§ 4) keep descriptive keys (`[EF-Nezha2]`, `[Exemplar-Feeder]`); the unidentified
`[Scheiter-tutorial-dialogue]` is a placeholder, not a citation. Quotes are short (a sentence or a short paragraph), marked,
attributed with key and location, and never used out of context. A digest opens by naming the sources it is based on.

Status legend:
- **Access**: `open` (freely available) · `gated` (paywall / library) · `internal` (Alex-owned / prior work).
- **Redistribution**: `no` (copyrighted, do not commit) · `yes:<license>` (permissive, may commit) · `n/a` (link-only,
  nothing stored) · `TBD` (must confirm before committing the artifact).
- Stored artifacts that are copyrighted live git-ignored under `materials/papers/` (see that folder's README).

---

## 1. Learning-science & pedagogy sources (ingested / in progress)

### [Scheiter-2026] — primary ingested source
- **Podcast**: *They Talk Tech* (c't / heise), live episode from the University:Future Festival 2026:
  "Live mit Katharina Scheiter: KI und Bildung – Verlernen wir gerade, wie man denkt?"
- **Guest**: Prof. Dr. Katharina Scheiter (Professor of teaching-and-learning research / digital education, University of
  Potsdam). **Host**: c't *They Talk Tech* (normally co-hosted with Svea Eckert; she is absent in this live episode).
- **Festival session**: https://festival.hfd.digital/de/sessions-2026/?id=1191986
- **Related interview** (t3n): https://t3n.de/news/hirnforscher-warnen-chatgpt-1712547
- **MIT Technology Review 07/2025** (German ed., referenced in the episode): https://shop.t3n.de/collections/mit-technology-review/products/mit-technology-review-07-2025
- **Local artifacts**: `materials/They Talk Tech transcript.txt` (German original), `materials/They Talk Tech transcript_EN.txt`
  (our English translation). **Digest**: `digests/scheiter-they-talk-tech_digest.md`.
- **Access**: `open` (podcast). **Redistribution**: `no` — the transcript + translation are derivative of copyrighted
  audio. Our digest/notes (our own writing) are fine to commit; the transcript files stay local-only (see § Licensing).

## 2. Learning-science, tutoring & programming-education corpus (research iteration 1, 2026-07-15)

Assembled by the first autonomous research loop. Full triage + agenda-mapping + read-priority: `notes-learnings-insights_for_building_tutor/05_research-corpus_iteration-1.md`. Local PDFs live in `materials/papers/` (git-ignored). All are third-party copyrighted unless a specific redistribution license is noted; **none are committed** (see § Licensing).

### 2a. Downloaded (local copies in `materials/papers/`)

| Key | Citation | Local file | Access |
|---|---|---|---|
| [Bauer-etal-2025] | Bauer, E., Greiff, S., Graesser, A.C., Scheiter, K., Sailer, M. (2025). Looking beyond the hype: understanding the effects of AI on learning. *Educational Psychology Review* 37, 45. DOI 10.1007/s10648-025-10020-8. | `Bauer-etal-2025_Looking-beyond-the-hype_EPR.pdf` | open (**CC-BY 4.0**) |
| [Kosmyna-etal-2025] | Kosmyna, N., Hauptmann, E., Yuan, Y.T., Situ, J., Liao, X.-H., Beresnitzky, A.V., Braunstein, I., Maes, P. (2025). Your Brain on ChatGPT: Accumulation of Cognitive Debt… *arXiv:2506.08872*. | `Kosmyna-etal-2025_Your-brain-on-ChatGPT_arXiv-2506.08872.pdf` | open (arXiv) |
| [Fan-etal-2025] | Fan, Y., Tang, L., Le, H., Shen, K., Tan, S., Zhao, Y., et al. (2025). Beware of metacognitive laziness… *British Journal of Educational Technology* 56, 489-530 (preprint arXiv:2412.09315, 2024; the local file is the preprint). | `Fan-etal-2025_Metacognitive-laziness_BJET-arXiv-2412.09315.pdf` | open (arXiv preprint) |
| [Weintrop-Wilensky-2019] | Weintrop, D., Wilensky, U. (2019). Transitioning from introductory block-based and text-based environments to professional programming languages… *Computers & Education*. | `Weintrop-Wilensky-2019_Block-to-text-transition_CompEdu.pdf` | open (author copy) |
| [Schmucker-etal-2024] | Schmucker, R., Xia, M., Azaria, A., Mitchell, T. (2024). Ruffle&Riley: Insights from Designing and Evaluating an LLM-Based Conversational Tutoring System. *AIED'24*, 75-90 (arXiv:2404.17460). DOI 10.1007/978-3-031-64302-6_6. | `Schmucker-etal-2024_Ruffle-Riley_AIED-arXiv-2404.17460.pdf` | open (arXiv) |
| [Schmucker-etal-2023] | Schmucker, R., et al. (2023). Ruffle&Riley: Towards the Automated Induction of Conversational Tutoring Systems. *arXiv:2310.01420*. | `Schmucker-etal-2023_Ruffle-Riley-induction_arXiv-2310.01420.pdf` | open (arXiv) |
| [Kasneci-Kasneci-2026] | Kasneci, E., Kasneci, G. (2026). Sycophancy is an Educational Safety Risk: Why LLM Tutors Need Sycophancy Benchmarks. *arXiv:2605.14604*. | `Kasneci-Kasneci-2026_Sycophancy-educational-safety-risk_arXiv-2605.14604.pdf` | open (arXiv) |
| [Ding-etal-2024] | Ding, Y., Hu, H., Zhou, J., Chen, Q., Jiang, B., He, L. (2024). Boosting Large Language Models with Socratic Method for Conversational Mathematics Teaching (SocraticLLM, dataset SocraticMATH). *Proc. CIKM '24* (arXiv:2407.17349). | `Ding-etal-2024_SocraticLLM-conversational-math-teaching_arXiv-2407.17349.pdf` | open (arXiv) |
| [Henkel-etal-2024] | Henkel, O., Horne-Robinson, H., Kozhakhmetova, N., Lee, A. (2024). Effective and scalable math support: … AI-tutor on math achievement in Ghana. *arXiv:2402.09809*. | `Henkel-etal-2024_AI-tutor-math-Ghana_arXiv-2402.09809.pdf` | open (arXiv) |
| [Chase-etal-2009] | Chase, C.C., Chin, D.B., Oppezzo, M.A., Schwartz, D.L. (2009). Teachable Agents and the Protégé Effect. *J. Science Education and Technology* 18. DOI 10.1007/s10956-009-9180-4. | `Chase-etal-2009_Protege-effect-teachable-agents_JSET.pdf` | open (author copy, Stanford AAALab) |
| [Munshi-etal-2022] | Munshi, A., Biswas, G., et al. (2022). Analyzing Adaptive Scaffolds that Help Students Develop SRL Behaviors (Betty's Brain). *arXiv:2202.09698*. | `Munshi-etal-2022_Bettys-Brain-adaptive-scaffolds_arXiv-2202.09698.pdf` | open (arXiv) |
| [Biswas-etal-2004] | Biswas, G., Leelawong, K., et al. (2004). Developing Learning by Teaching Environments that support Self-Regulated Learning (Betty's Brain). *ITS'04*. | `Biswas-etal-2004_Bettys-Brain-SRL_ITS.pdf` | open (author copy) |
| [Kazemitabaar-etal-2022] | Kazemitabaar, M., Weintrop, D., et al. (2022). CodeStruct: … Intermediary Programming Environment for Novices to Transition from Scratch to Python. *IDC'22*. | `Kazemitabaar-etal-2022_CodeStruct-Scratch-to-Python_IDC.pdf` | open (author copy) |
| [Sharma-etal-2026] | Sharma, P., Sha, Y., Fofang, J. S. B. E., Yan, B., Turner, J. A., Balay, N., Asare, H. O., Stewart, A. E. B., Walker, E. (2026). Hybrid LLM-Embedded Dialogue Agents for Learner Reflection: Designing Responsive and Theory-Driven Interactions. *CHI'26* (arXiv:2602.20486). DOI 10.1145/3772318.3791582. | `Sharma-etal-2026_Hybrid-LLM-reflection-dialogue_CHI-arXiv-2602.20486.pdf` | open (arXiv) |
| [Mayer-Moreno-2002] | Mayer, R.E., Moreno, R. (2002). Aids to computer-based multimedia learning. *Learning and Instruction*. | `Mayer-Moreno-2002_Aids-to-multimedia-learning_LI.pdf` | open (author copy) |
| [Sentance-2021] | Sentance, S. (2021). Teaching programming with PRIMM: the importance of classroom talk. In *Understanding computing education* (Vol. 1), Proceedings of the Raspberry Pi Foundation Research Seminar series. | `Sentance-2021_PRIMM-classroom-talk_RPF-seminar.pdf` | open (RPi) |
| [PalChowdhury-etal-2024] | Pal Chowdhury, S., Zouhar, V., Sachan, M. (2024). AutoTutor meets Large Language Models: A Language Model Tutor with Rich Pedagogy and Guardrails (MWPTutor). *Learning@Scale'24*, DOI 10.1145/3657604.3662041 (arXiv:2402.09216). Code: github.com/eth-lre/MWPTutor. | `PalChowdhury-etal-2024_AutoTutor-meets-LLMs-MWPTutor_LAS-arXiv-2402.09216.pdf` | open (arXiv mirror of gated ACM paper) |
| [Lucas-etal-2026] | Lucas, C., Bihani, A., Kukka, R., Tsai, C.-H., Sarker, J., Imran, M. M. (2026). Towards SocratiCode: Designing a Generative AI-Based Programming Tutor for K-12 Students through a 4-Week Participatory Design Study. *arXiv:2605.17857*. | `Lucas-etal-2026_SocratiCode-K12-programming-tutor_arXiv-2605.17857.pdf` | open (arXiv) |
| [Gupta-etal-2025] | Gupta, R., Goyal, H., Kumar, D., Mehra, A., Sharma, S., Mittal, K., et al. (2025). Sakshm AI: Advancing AI-Assisted Coding Education for Engineering Students in India Through Socratic Tutoring and Comprehensive Feedback. *arXiv:2503.12479*. | `Gupta-etal-2025_Sakshm-AI-Socratic-coding-tutor_arXiv-2503.12479.pdf` | open (arXiv) |

Batch 2, obtained by Alex through library access (2026-12-22). Keys and file names follow the Author[s]-year form. Triage only;
none is digested yet.

| Key | Citation | Local file | Access |
|---|---|---|---|
| [Xie-etal-2025] | Xie, W., Shi, H., Li, Y., Liu, J. (2025). STAP: A Socratic Tutor for Adaptive Programming with Pedagogical Scaffolding. *Proc. ISAIE '25*. DOI 10.1145/3775073.3775165. | `Xie-etal-2025_STAP-Socratic-tutor-adaptive-programming_ISAIE.pdf` | gated (ACM) |
| [Sun-etal-2026] | Sun, D., Zheng, Y., Xu, J., Yang, Z. (2026). When Generative AI Meets Socratic Method: Investigating Programming Learning Dynamics Through Behaviours, Interaction Qualities and Perceptions. *J. Computer Assisted Learning* 42(2), e70210. DOI 10.1002/jcal.70210. | `Sun-etal-2026_GenAI-meets-Socratic-method-programming_JCAL.pdf` | gated (Wiley) |
| [Blasco-Charisi-2025] | Blasco, A., Charisi, V. (2025). AI Chatbots in K-12 Education: An Experimental Study of Socratic vs. Non-Socratic AI Agents and the Role of Step-by-Step Reasoning. *SSRN working paper 5040921*, version of 2025-11-22 (earlier title: "The Impact of Large Language Models on Students: A Randomised Study of Socratic vs. Non-Socratic AI"). | `Blasco-Charisi-2025_Socratic-vs-non-Socratic-AI-K12_SSRN-5040921.pdf` | gated (SSRN, browser only) |
| [Sinha-Kapur-2021] | Sinha, T., Kapur, M. (2021). When Problem Solving Followed by Instruction Works: Evidence for Productive Failure. *Review of Educational Research* 91(5), 761–798. DOI 10.3102/00346543211019105. | `Sinha-Kapur-2021_Evidence-for-productive-failure_RER.pdf` | gated (SAGE) |
| [Kapur-Roll-2023] | Kapur, M., Roll, I. (2023). Productive Failure. In C. E. Overson, C. M. Hakala, L. L. Kordonowy, V. A. Benassi (Eds.), *In Their Own Words: What Scholars and Teachers Want You to Know About Why and How to Apply the Science of Learning in Your Academic Setting*. Society for the Teaching of Psychology (APA Division 2). | `Kapur-Roll-2023_Productive-failure_In-Their-Own-Words-chapter.pdf` | open (e-book chapter) |
| [Loibl-etal-2017] | Loibl, K., Roll, I., Rummel, N. (2017). Towards a Theory of When and How Problem Solving Followed by Instruction Supports Learning. *Educational Psychology Review* 29, 693–715 (online 2016). DOI 10.1007/s10648-016-9379-x. | `Loibl-etal-2017_Theory-of-problem-solving-before-instruction_EPR.pdf` | gated (Springer) |
| [Sentance-Waite-2017] | Sentance, S., Waite, J. (2017). PRIMM: Exploring pedagogical approaches for teaching text-based programming in school. *Proc. WiPSCE '17* (2-page paper). DOI 10.1145/3137065.3137084. | `Sentance-Waite-2017_PRIMM_WiPSCE.pdf` | gated (ACM) |
| [Sentance-etal-2019] | Sentance, S., Waite, J., Kallia, M. (2019). Teaching computer programming with PRIMM: a sociocultural perspective. *Computer Science Education* 29(2–3), 136–176. DOI 10.1080/08993408.2019.1608781. | `Sentance-etal-2019_PRIMM-sociocultural-perspective_CSE-author-copy.pdf` | author pre-print |
| [Chi-etal-1989] | Chi, M. T. H., Bassok, M., Lewis, M. W., Reimann, P., Glaser, R. (1989). Self-Explanations: How Students Study and Use Examples in Learning to Solve Problems. *Cognitive Science* 13(2), 145–182. DOI 10.1207/s15516709cog1302_1. | `Chi-etal-1989_Self-explanations-studying-examples_CogSci.pdf` | gated (Wiley) |
| [Chi-etal-1994] | Chi, M. T. H., de Leeuw, N., Chiu, M.-H., LaVancher, C. (1994). Eliciting Self-Explanations Improves Understanding. *Cognitive Science* 18(3), 439–477. DOI 10.1207/s15516709cog1803_3. | `Chi-etal-1994_Eliciting-self-explanations_CogSci.pdf` | gated (Wiley) |
| [Chi-Wylie-2014] | Chi, M. T. H., Wylie, R. (2014). The ICAP Framework: Linking Cognitive Engagement to Active Learning Outcomes. *Educational Psychologist* 49(4), 219–243. DOI 10.1080/00461520.2014.965823. | `Chi-Wylie-2014_ICAP-framework_EdPsych.pdf` | gated (T&F) |
| [Sibley-etal-2025] | Sibley, L., Fabian, A., Plicht, C., Pagano, L., Ehrhardt, N., Wellert, L., Bohl, T., Lachner, A. (2025). Adaptive teaching with technology enhances lasting learning. *Learning and Instruction* 99, 102141. DOI 10.1016/j.learninstruc.2025.102141. | `Sibley-etal-2025_Adaptive-teaching-lasting-learning_LI.pdf` | gated (Elsevier) |
| [Kruger-Dunning-1999] | Kruger, J., Dunning, D. (1999). Unskilled and Unaware of It: How Difficulties in Recognizing One's Own Incompetence Lead to Inflated Self-Assessments. *J. Personality and Social Psychology* 77(6), 1121–1134. DOI 10.1037/0022-3514.77.6.1121. | `Kruger-Dunning-1999_Unskilled-and-unaware_JPSP.pdf` | gated (APA) |
| [Lee-etal-2011] | Lee, I., Martin, F., Denner, J., Coulter, B., Allan, W., Erickson, J., Malyn-Smith, J., Werner, L. (2011). Computational Thinking for Youth in Practice. *ACM Inroads* 2(1), 32–37. DOI 10.1145/1929887.1929902. | `Lee-etal-2011_Computational-thinking-youth-practice_ACM-Inroads.pdf` | gated (ACM) |
| [Zimmerman-2002] | Zimmerman, B. J. (2002). Becoming a Self-Regulated Learner: An Overview. *Theory Into Practice* 41(2), 64–70. DOI 10.1207/s15430421tip4102_2. | `Zimmerman-2002_Becoming-a-self-regulated-learner_TIP.pdf` | gated (T&F) |
| [Morrison-etal-2015] | Morrison, B. B., Margulieux, L. E., Guzdial, M. (2015). Subgoals, Context, and Worked Examples in Learning Computing Problem Solving. *Proc. ICER '15*. DOI 10.1145/2787622.2787744. | `Morrison-etal-2015_Subgoals-worked-examples-computing_ICER.pdf` | gated (ACM) |
| [Lister-etal-2004] | Lister, R., Adams, E. S., Fitzgerald, S., et al. (2004). A Multi-National Study of Reading and Tracing Skills in Novice Programmers. *ITiCSE Working Group Reports* (SIGCSE Bulletin 36(4)). DOI 10.1145/1044550.1041673. | `Lister-etal-2004_Reading-and-tracing-skills-novices_ITiCSE-WG.pdf` | gated (ACM) |
| [Risko-Gilbert-2016] | Risko, E. F., Gilbert, S. J. (2016). Cognitive Offloading. *Trends in Cognitive Sciences* 20(9), 676–688. DOI 10.1016/j.tics.2016.07.002. | `Risko-Gilbert-2016_Cognitive-offloading_TiCS.pdf` | gated (Cell Press) |

### 2b. Relevant-but-inaccessible — RANKED to fetch (Alex)

Full ranked rationale: `notes-learnings-insights_for_building_tutor/05_research-corpus_iteration-1.md § B`. Hand-off list with
links: `MISSING-RESOURCES.md`. Everything else once listed here is now in § 2a.

1. [Mladenovic-etal-2024] — "From Blocks to Text: Bridging Programming Misconceptions" (Mladenović, Žanko & Zaharija, 2024), *J. Educational Computing Research* 62(5):1082-1106, DOI 10.1177/07356331241240047. **Top lead** (micro:bit MakeCode->Python, 163 sixth-graders). `gated`, no open mirror. Same-lineage related (also gated, lower priority): [Mladenovic-etal-2021] Mladenović, Žanko & Granić, IJCCI 29:100279, DOI 10.1016/j.ijcci.2021.100279 "…text to blocks and back"; [Zanko-etal-2023] Žanko, Mladenović & Krpan, *J. Computers in Education* 10(1):1-26, DOI 10.1007/s40692-022-00225-z "…impact on programming misconceptions".
2. [Scheiter-tutorial-dialogue] — the *specific* Scheiter LLM tutorial-dialogue system from the podcast. **`[unconfirmed]`** — not in her Potsdam list; candidates in the corpus doc. Prof. Scheiter did not reply to the enquiry.
3. [Kapur-2008] — Productive Failure, *Cognition and Instruction* 26(3):379-424, DOI 10.1080/07370000802212669. `gated`. Lower urgency now: [Sinha-Kapur-2021] (meta-analysis) and [Kapur-Roll-2023] (overview by the originators) are in § 2a.
4. [Sweller-etal-2011] / [Mayer-2009] — Cognitive Load Theory and Multimedia Learning books. `gated` (only if we go deep).

### 2c. Open-source tutor systems studied for their prompts (local snapshots in `materials/repos/`, git-ignored)

| Key | What | Pinned version | Local snapshot | Access / redistribution |
|---|---|---|---|---|
| [LearnHarness-2026] | LearnHarness, "an agent harness for learning": AI agents that probe the learner's current understanding, plan a dependency map to the goal, teach one reasoning step at a time, run separate practice sessions, and keep a knowledge graph of propositions across sessions. Of interest: its system prompts and how they are composed (base prompt + per-agent fragments + shared fragments, with per-user overrides). GitHub account `amosblomqvist`. https://github.com/amosblomqvist/learnharness · https://learnharness.ai | commit `0f4252e` (2026-12-20), release v0.9.3 | `materials/repos/learnharness/` (sparse: prompts, prompt loader, docs, skill) | open; **AGPL-3.0**. Do not copy prompt text or code into this repo (it would bring AGPL obligations); describe in our own words, short marked quotes only, cite key + file path + commit. |

### 2d. Learner-model research (A5, 2026-12-23; link-only)

Read for the learner-model schema (`tutor-build/learner-model-schema-proposal.md`; digest `digests/learner-model-research_digest.md`).
Read online through read-only research sub-agents, partly through a summarising fetch tool; nothing stored locally. Access
`open` (author copy, preprint or open access); redistribution `n/a` (link-only).

| Key | Citation | URL read |
|---|---|---|
| [Pelanek-2017] | Pelánek, R. (2017). Bayesian knowledge tracing, logistic models, and beyond: an overview of learner modeling techniques. *User Modeling and User-Adapted Interaction* 27, 313–350. DOI 10.1007/s11257-017-9193-2. (Author preprint.) | https://www.fi.muni.cz/~xpelanek/publications/umuai-overview.pdf |
| [Pelanek-2014] | Pelánek, R. (2014). Application of time decay functions and the Elo system in student modeling. *Proc. 7th Int. Conf. on Educational Data Mining*, 21–27. | https://www.fi.muni.cz/~xpelanek/publications/decay-elo.pdf |
| [Corbett-Anderson-1992] | Corbett, A. T., & Anderson, J. R. (1992). Knowledge tracing in the ACT Programming Tutor. *Proc. 14th Annual Conf. of the Cognitive Science Society*, 623–627. (The 1995 UMUAI paper, DOI 10.1007/BF01099821, is gated and was not read.) | https://escholarship.org/uc/item/0873k1nz |
| [Cepeda-etal-2006] | Cepeda, N. J., Pashler, H., Vul, E., Wixted, J. T., & Rohrer, D. (2006). Distributed practice in verbal recall tasks: a review and quantitative synthesis. *Psychological Bulletin* 132(3), 354–380. DOI 10.1037/0033-2909.132.3.354. (Author copy.) | https://www.yorku.ca/ncepeda/publications/CPVWR2006.pdf |
| [Agarwal-etal-2021] | Agarwal, P. K., Nunes, L. D., & Blunt, J. R. (2021). Retrieval practice consistently benefits student learning: a systematic review of applied research in schools and classrooms. *Educational Psychology Review* 33, 1409–1453. DOI 10.1007/s10648-021-09595-9. (OSF preprint read.) | https://osf.io/download/xe9kv/ |
| [Settles-Meeder-2016] | Settles, B., & Meeder, B. (2016). A trainable spaced repetition model for language learning. *Proc. ACL 2016*, 1848–1858. DOI 10.18653/v1/P16-1174. | https://aclanthology.org/P16-1174.pdf |
| [Bull-Vatrapu-2012] | Bull, S., & Vatrapu, R. (2012). Negotiated learner models for today. *Proc. ICCE 2012*, 96–99. DOI 10.58459/icce.2012.555. | https://library.apsce.net/index.php/ICCE/article/download/555/505/991 |
| [Bull-2016] | Bull, S. (2016). Negotiated learner modelling to maintain today's learner models. *Research and Practice in Technology Enhanced Learning* 11, art. 10. DOI 10.1186/s41039-016-0035-3. CC BY 4.0. | https://europepmc.org/article/PMC/PMC6302918 |
| [Leonardou-etal-2022] | Leonardou, A., Rigou, M., Panagiotarou, A., & Garofalakis, J. (2022). Effect of OSLM features and gamification motivators on motivation in DGBL: pupils' viewpoint. *Smart Learning Environments* 9, art. 14. DOI 10.1186/s40561-022-00195-w. CC BY 4.0. (Read in part.) | https://europepmc.org/article/PMC/PMC8924733 |
| [Park-etal-2023] | Park, J. S., O'Brien, J., Cai, C. J., Morris, M. R., Liang, P., & Bernstein, M. S. (2023). Generative agents: interactive simulacra of human behavior. *Proc. UIST '23*. arXiv:2304.03442. | https://arxiv.org/abs/2304.03442 |
| [Chen-etal-2025] | Chen, Niu, Li, Liu, Zheng, Tang, Li, Xiong, & Li (2025; initials: check the arXiv page). HaluMem: evaluating hallucinations in memory systems of agents. arXiv:2511.03506 (preprint; v3 2026). | https://arxiv.org/abs/2511.03506 |
| [Wu-etal-2025] | Wu, Yao, Zhang, Shi, Jiang, Li, & Liu (2025; initials: check the arXiv page). Teaching according to students' aptitude: personalized mathematics tutoring via persona-, memory-, and forgetting-aware LLMs (TASA). arXiv:2511.15163 (preprint). CC BY 4.0. | https://arxiv.org/abs/2511.15163 |
| [Hooshyar-etal-2025] | Hooshyar, Yang, Šír, Kärkkäinen, Hämäläinen, Cukurova, & Azevedo (2025; initials: check the arXiv page). Problems with large language models for learner modelling: why LLMs alone fall short for responsible tutoring in K–12 education. arXiv:2512.23036 (preprint). | https://arxiv.org/abs/2512.23036 |

### 2e. How science knows (2026-12-29; link-only)

Read for `digests/how-science-knows_research-digest.md`. Found by web search on 2026-12-29. "Read": fetched and read by a
read-only research sub-agent; "summary only": the page blocked automated reading, and only the search tool's result summary was
seen. Nothing stored locally. Access `open`; redistribution `n/a` (link-only).

| Key | Citation | Status | URL |
|---|---|---|---|
| [Feynman-1974] | Feynman, R. P. (1974). Cargo Cult Science (Caltech commencement address). *Engineering and Science* 37(7). | read | https://calteches.library.caltech.edu/51/2/CargoCult.htm |
| [NSTA-2020] | National Science Teaching Association (2020). Position statement "Nature of Science" (adopted January 2020). | read | https://www.nsta.org/nstas-official-positions/nature-science |
| [UCMP-UndSci-misconceptions] | University of California Museum of Paleontology, *Understanding Science*, "Correcting misconceptions". | read (the last section only as a summary) | https://undsci.berkeley.edu/for-educators/prepare-and-plan/correcting-misconceptions/ |
| [UCMP-UndSci-tentative] | University of California Museum of Paleontology, *Understanding Science*, "Too tentative? Is the scientific community's confidence in the ideas accurately portrayed?". | read | https://undsci.berkeley.edu/understanding-science-101/a-scientific-approach-to-life-a-science-toolkit/too-tentative-is-the-scientific-communitys-confidence-in-the-ideas-accurately-portrayed/ |
| [UCMP-UndSci-research] | University of California Museum of Paleontology, *Understanding Science*, "Educational research" (summary of studies on teaching the nature of science). | read | https://undsci.berkeley.edu/teaching/educational_research.php |
| [UCMP-UndSci-peer-review] | University of California Museum of Paleontology, *Understanding Science*, "Scrutinizing science: Peer review". | read | https://undsci.berkeley.edu/understanding-science-101/how-science-works/scrutinizing-science-peer-review/ |
| [SERC-Uncertainty] | Science Education Resource Center, Carleton College, Quantitative Skills: "What is Measurement and Uncertainty?" and "How to teach measurement and uncertainty". | read | https://serc.carleton.edu/quantskills/teaching_methods/uncertainty/what.html , https://serc.carleton.edu/quantskills/teaching_methods/uncertainty/how.html |
| [NASEM-2019] | National Academies of Sciences, Engineering, and Medicine (2019). *Reproducibility and Replicability in Science*. The National Academies Press. DOI 10.17226/25303. | summary only | https://www.nationalacademies.org/read/25303/chapter/4 |
| [RoyalSociety-motto] | The Royal Society, "History of the Royal Society" (the motto *Nullius in verba*). | summary only | https://www.royalsociety.org/about-us/who-we-are/history/ |
| [NGSS-AppH] | NGSS Lead States (2013). *Next Generation Science Standards: For States, By States*, Appendix H: The Nature of Science. The National Academies Press. | summary only | https://nap.nationalacademies.org/read/18290/chapter/14 |
| [vanderBles-etal-2019] | van der Bles, A. M., van der Linden, S., Freeman, A. L. J., Mitchell, J., Galvao, A. B., Zaval, L., & Spiegelhalter, D. J. (2019). Communicating uncertainty about facts, numbers and science. *Royal Society Open Science* 6(5), 181870. DOI 10.1098/rsos.181870. | summary only | https://pmc.ncbi.nlm.nih.gov/articles/PMC6549952/ |

## 3. Hardware & platform references (from the exemplar tutorials)

Link-only unless noted; nothing stored locally. Access `open`, redistribution `n/a` (we link, not copy).

| Key | What | URL |
|---|---|---|
| [EF-Nezha2] | Elecfreaks Nezha Pro / Nezha2 breakout board wiki | https://wiki.elecfreaks.com/en/microbit/expansion-board/nezha-v2/ |
| [EF-Crash] | PlanetX Crash Sensor (EF05008) | https://wiki.elecfreaks.com/en/microbit/sensor/planet-x-sensors/Plant_X_EF05008/ |
| [EF-Motor] | PlanetX Smart Brick Motor (EF05071) | https://wiki.elecfreaks.com/en/microbit/sensor/planet-x-sensors/Plant_X_EF05071 |
| [EF-Button] | PlanetX Button (EF05017) | https://wiki.elecfreaks.com/en/microbit/sensor/planet-x-sensors/Plant_X_EF05017 |
| [EF-Analog] | PlanetX analog input module (EF05018) | https://wiki.elecfreaks.com/en/microbit/sensor/planet-x-sensors/Plant_X_EF05018 |
| [EF-Light] | PlanetX Light Sensor (EF05001) | https://wiki.elecfreaks.com/en/microbit/sensor/planet-x-sensors/Plant_X_EF05001/ |
| [EF-Ring] | PlanetX Rainbow LED Ring (EF05015) | https://wiki.elecfreaks.com/en/microbit/sensor/planet-x-sensors/Plant_X_EF05015/ |
| [EF-Feeder] | Hackster "micro:bit remote feeder" build (feeder exemplar basis) | https://www.hackster.io/EFELECFREAKS/how-to-build-a-micro-bit-remote-feeder-with-kidsiot-7470c4 |
| [EF-Lighthouse] | Elecfreaks Nezha Pro Ocean Kit case 07 "lighthouse" (LightTower basis) | https://wiki.elecfreaks.com/en/microbit/building-blocks/nezha-pro-ocean-kit/case-07-lighthouse |
| [pxt-nezha2] | MakeCode extension source (Nezha2) | https://github.com/elecfreaks/pxt-nezha2 |
| [pxt-planetx] | MakeCode extension source (PlanetX) | https://github.com/elecfreaks/pxt-planetx |
| [mc-reactive] | MakeCode micro:bit reactivity / event model reference | https://makecode.microbit.org/device/reactive |
| [Adafruit-CP-Troubleshooting] | Adafruit, "Welcome to CircuitPython": Troubleshooting (CIRCUITPY missing, BOOT drive, safe mode, REPL); read 2026-12-23 | https://learn.adafruit.com/welcome-to-circuitpython/troubleshooting |
| [CP-BPI-Bit-S2] | circuitpython.org board page for the BPI-Bit-S2 (firmware releases, TinyUF2 bootloader, how to enter it); read 2026-12-23 | https://circuitpython.org/board/bpi_bit_s2/ |

## 4. Internal / prior-work sources

| Key | What | Location | Owner |
|---|---|---|---|
| [Exemplar-Feeder] | "The Gate Guardian" feeder tutorial (MakeCode era) | Alex's local project folder `Crash-Sensor_Mini-Challenge/` (outside this repository, not public) | Alex + earlier AI persona |
| [Exemplar-Lighthouse] | "Lighthouse Keeper Mode" transfer-learning tutorial | Alex's local project folder `LightTower-challenge/` (outside this repository, not public) | Alex + earlier AI persona |
| [Exp16] | Exp16 CircuitPython driver library and stage scripts for the BPI-Bit-S2, Nezha2 and PlanetX modules (beta) | this repository, `../2026-09_Exp16_BPI-Bit-S2_CircuitPy_PlanetX/` (`README.md`, `lib/`, `Notes/student-api-portability.md`) | Alex + the assisting persona |
| [AI-Persona] | the assisting AI persona used to build the Tutor (working style, evidence and record-keeping practices, handoff block); credited where the Tutor adapts its practices; the Tutor never reads it | https://github.com/AlexHentschel/circuitpython-experiments/tree/master/ai-persona (this repository, `../ai-persona/`) | Alex |

Access `internal` ([Exp16], [AI-Persona]: public, in this repository). Licence of this repository's own work (DI-28, 2026-12-26): code
under the PolyForm Noncommercial License 1.0.0, text under CC BY-NC-SA 4.0 (`../LICENSE.md`); the exemplar tutorials stay unpublished. Digest: `digests/exemplar-tutorials_pedagogy-and-stack_digest.md`.

---

## Licensing & redistribution status (commit-decision table)

| Source | Type | Access | Redistribution | Committed? | Local path |
|---|---|---|---|---|---|
| [Scheiter-2026] transcript (DE) | media transcript | open | **no** (copyrighted audio) | no (git-ignored; scrubbed from branch history; a merged PR on GitHub still exposes it, accepted) | `materials/They Talk Tech transcript.txt` |
| [Scheiter-2026] translation (EN) | derivative transcript | open | **no** | no (git-ignored; never committed) | `materials/They Talk Tech transcript_EN.txt` |
| [Scheiter-2026] our digest | our writing | — | yes (ours) | yes | `digests/scheiter-they-talk-tech_digest.md` |
| [Kosmyna-etal-2025] Your Brain on ChatGPT | preprint | open (arXiv) | TBD (confirm arXiv license line before committing) | no | `materials/papers/Kosmyna-etal-2025_…pdf` |
| [Bauer-etal-2025] Looking beyond the hype | journal article | open | **yes — CC-BY 4.0** (may be force-added if desired) | no (kept ignored by default) | `materials/papers/Bauer-etal-2025_…pdf` |
| Research iteration-1 arXiv/author-copy corpus (§2a, 17 further PDFs) | preprints / author copies | open | TBD per item (arXiv non-exclusive licenses vary; author copies are publisher-copyright) | no | `materials/papers/*` (git-ignored) |
| Batch 2 (§2a, 18 PDFs, library access) | publisher copies, author pre-print, e-book chapter, SSRN working paper | gated (except [Kapur-Roll-2023]) | **no** (publisher copyright; [Kapur-Roll-2023] e-book is free to read, redistribution TBD) | no | `materials/papers/*` (git-ignored) |
| [LearnHarness-2026] snapshot (§2c) | open-source code + prompts | open | **AGPL-3.0**: not committed; no verbatim prompt text in our files beyond short marked quotes | no | `materials/repos/learnharness/` (git-ignored) |
| Hardware wiki/GitHub refs (§3) | web | open | n/a (link-only) | n/a | — |
| Exemplar tutorials (§4) | prior work | internal | Alex's own | external | local folders (§4) |

### Recommended actions (Alex's decision)
1. Keep the transcript and translation local-only (git-ignored; branch history scrubbed).
2. Before committing any file under `materials/papers/`, confirm a permissive license and record it above.
3. Confirm the publication scope of the `circuitpython-experiments` repo (see `README.md` § Publication scope caution).
