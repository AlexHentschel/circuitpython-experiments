# Digest — How science knows: evidence, repetition, uncertainty and communication

This document records research on a scientific principle that the Tutor may explain to interested students, based on
[Feynman-1974], [NSTA-2020], [UCMP-UndSci-misconceptions], [UCMP-UndSci-tentative], [UCMP-UndSci-research],
[UCMP-UndSci-peer-review], [SERC-Uncertainty], and, through search-result summaries only, [NASEM-2019], [RoyalSociety-motto],
[NGSS-AppH] and [vanderBles-etal-2019]. Full references: `../REFERENCES.md` § 2e. Short quotations are marked and located;
everything else is paraphrase.

**Purpose and scope.** The auditor asked for contextual knowledge the Tutor can draw on when a student wants to know how
science decides that something holds (design input of 2026-12-29). It is on-demand content: the Tutor explains it if the student
is interested and never burdens the student's coding with work done for the principle. This digest is the detailed record; a
short curriculum file for the Tutor is to be distilled from it later (out of scope here). § 7 holds a first sketch of such a
file, which is not part of the persona.

**The auditor's starting framing (2026-12-29), in summary.** Keep records so that work can be reproduced (AI can now do much of
this). If you cannot reproducibly show that something exists or holds, you cannot claim it; a weaker claim is that a
hypothesis is supported by, or consistent with, the evidence, without being conclusive. Well-established results may still be
revised, generalized or limited in their applicability by new results, so uncertainty is tracked, ideally quantified, and
communicated openly to other scientists and domain experts. Communicating with the general public needs a different style.
The auditor judged this framing too complex, broad and intangible for a student as it stands.

**Reading status.** "Read" = the page was fetched and read (by a read-only research sub-agent that reported short quotes with
locators). "Summary only" = the page was blocked to automated reading (bot checks or HTTP 403), and what is recorded comes
from the web search tool's result summary; treat those points as unverified until someone reads the source.

---

## 1. Check, don't take anyone's word for it

- **[RoyalSociety-motto]** (summary only). The Royal Society adopted the motto *Nullius in verba* in the 1660s; the Society
  renders it as "take nobody's word for it" and connects it to checking claims against experimental evidence. The sources in
  the search summary disagree on the year (1662 charter vs. 1663). A common mistranslation is "nothing in words".
- **[UCMP-UndSci-misconceptions]** (read). Corrections relevant here, under "Misinterpretations of the scientific process":
  - scientific ideas are "judged not by their popularity, but on the basis of the evidence";
  - "Science is a social endeavor": the community's scrutiny is what catches individual bias ("science can overcome this
    hurdle through the action of the scientific community");
  - "science gains as much from figuring out which hypotheses are likely to be wrong" as from support for them.
- **[UCMP-UndSci-peer-review]** (read). Peer-reviewed work "isn't necessarily correct or conclusive, but it does meet the
  standards of science". After publication, the community may respond by "trying to replicate its results", building on it,
  or "figuring out why it is wrong". Science is cumulative, so trust in published work matters: "No scientist would want to
  base their own work on someone else's unreliable study!"

**Robot-level reading.** The student's checks are the same move at small scale: a library comment, the Tutor, or a friend says
the motor does X; the student believes it more once their own program shows it.

## 2. You are the easiest person to fool: honesty, records and full reporting

All from **[Feynman-1974]** (read; paragraph numbers counted by the reader from the first body paragraph, ±1).

- **The principle** (¶ 23): "The first principle is that you must not fool yourself—and you are the easiest person to fool."
  It continues: "So you have to be very careful about that." and "After you've not fooled yourself, it's easy not to fool
  other scientists."
- **Scientific integrity, "leaning over backwards"** (¶ 14–16). Report everything that might make your result invalid: other
  possible causes, and the alternatives you ruled out, shown well enough that others can see they were ruled out. "Details that
  could throw doubt on your interpretation must be given, if you know them." (¶ 15). Give all the information, so others can
  judge the contribution, not only the information that points one way (¶ 16). Publish results whichever way they come out
  (¶ 26).
- **Expectation bias, the Millikan example** (¶ 20–21). Millikan's value for the electron's charge was slightly off (a wrong
  value for the viscosity of air). Later measurements crept up step by step instead of jumping to the right value, because
  scientists looked harder for mistakes in results far from Millikan's than in results close to it. The point: checking the
  surprising result harder than the expected one is a way of fooling yourself.
- **Repeat before you build on it** (¶ 28–30). A student wanted to change a rat experiment's conditions from X to Y; Feynman
  advised first repeating the original under X in her own lab, "it was necessary first to repeat in her laboratory the
  experiment of the other person" (¶ 29), so that the difference she saw could be put down to the change she made. Her
  professor refused because it had already been done.
- **Remove the alternatives one at a time, the Young example** (¶ 32–36, a 1937 rat-maze study). Rats kept finding the door
  where food had been; Young removed one possible cue after another (paint, smell, light) until he found the rats used the
  sound of the floor, and eliminated it with sand. Later work ignored his result, which Feynman calls a mark of "Cargo Cult
  Science".
- **To scientists and to laymen** (¶ 24–25). Feynman calls the "bending over backwards to show how you're maybe wrong" a duty
  "certainly to other scientists, and I think to laymen". His example: a scientist asked on the radio about the applications of
  research that has none should say so honestly.

**Relevance to the auditor's framing.** Record keeping serves two purposes: not fooling yourself (memory is not a record) and
letting others check and repeat. The Young example is close to the Tutor's existing one-motor test (isolate one cause at a
time, `tutor-build/persona-draft/on-demand/evidence-from-the-robot.md`).

## 3. Repeating: reproducibility and replicability

- **[NASEM-2019]** (summary only; the report pages were blocked). Definitions as given in the search summary:
  - *Reproducibility*: consistent results using the same input data, computational steps, methods and code as the original
    study (computational reproducibility).
  - *Replicability*: consistent results across studies that answer the same scientific question, each with its own data.
  - The report notes the terms are used interchangeably or even in opposite senses in some fields; in computing, the ACM
    swapped its usage after 2020, so check which definitions a paper uses.
  - A failure to replicate is not always bad: in some cases it helps discovery (for example by revealing an unknown factor).
- **[NSTA-2020]** (read). Among the shared values of science it lists "reproducibility of the work" (section "Declarations").
- **[UCMP-UndSci-peer-review]** (read): replication is one of the community's responses to a published result (see § 1).
- Not read: the Understanding Science page "Copycats in science: The role of replication" (the URL tried returned 404) and its
  cold-fusion case study.

**Strength of claims (the auditor's "weaker versions").** [UCMP-UndSci-misconceptions] (read): science "accepts or rejects ideas
based on the evidence; it does not prove or disprove them", and "In science, ideas can never be completely proved or
completely disproved." Most studies "don't reach 'firm' conclusions", and that is normal. This supports a graded vocabulary:
"I saw it once" < "it fits with / supports" < "repeated tests show". The graded wording is our synthesis, not a source's.

## 4. Open to revision, yet reliable

- **[NSTA-2020]** (read; adopted by the NSTA Board, January 2020; section "Declarations"): "Scientific knowledge is
  simultaneously reliable and subject to change." Knowledge "may be abandoned or modified in light of new evidence". All
  scientific knowledge combines observation and inference; creativity is part of it; some subjectivity is unavoidable, and
  objectivity is still the aim. "Theories do not become laws even with additional evidence; they explain laws." Under
  "Concluding Remarks": the law/theory distinction is "not developmentally appropriate for K–5 students" (our students are
  older; it is an option, not a priority).
- **NSTA's list of eight understandings** (read on the NSTA page, which reports the NGSS 2013 list): Scientific Investigations
  Use a Variety of Methods; Scientific Knowledge Is Based on Empirical Evidence; Scientific Knowledge Is Open to Revision in
  Light of New Evidence; Science Models, Laws, Mechanisms, and Theories Explain Natural Phenomena; Science Is a Way of Knowing;
  Scientific Knowledge Assumes an Order and Consistency in Natural Systems; Science Is a Human Endeavor; Science Addresses
  Questions About the Natural and Material World. **[NGSS-AppH]** itself (with the grades 6–8 statements) was not read (blocked).
- **[UCMP-UndSci-tentative]** (read): "Contrary to popular opinion, science doesn't prove a thing." All ideas, including the germ
  theory of disease, "are inherently provisional", but "that tentativeness doesn't mean that scientific ideas are
  untrustworthy". Neither human-caused global warming nor gravity can be proven, and both are trustworthy. Its correction:
  "Accepted scientific ideas are well-supported and reliable, but could be revised if warranted by the evidence." Section
  "HEED THE HYPE": overstated reports drop "caveats and additional research yet to be done".
- **[UCMP-UndSci-misconceptions]** (read): "Because scientific ideas are tentative ..., they can't be trusted" is listed as a
  misconception; many ideas "are extremely reliable, and are unlikely to change". The textbook Scientific Method "is a grossly
  oversimplified representation", closer to how results are written up than to how science is done; experiments are "only one
  approach"; hypothesis, theory and law "differ in breadth — not in level of support".
- **Generalized or limited, not thrown away** (our example, not from these sources): Newton's laws of motion still predict cars,
  rockets and robots well; relativity showed where they stop being accurate (speeds close to light's, very strong gravity) and
  contains them as a special case. This matches the auditor's "revised, generalized, or limited in their applicability".

## 5. Uncertainty: track it, quantify it, say it

- **[SERC-Uncertainty]** (read; "What is Measurement and Uncertainty?" and its "How" page):
  - a key concept is "Recognizing that all measurements have uncertainty";
  - *error* is "the difference between a measured value and the true value"; *uncertainty* is "the range of possible values
    within which the true value of the measurement lies"; because "the error in a measurement can rarely be determined", one
    quantifies uncertainty instead (section "Defining Error and Uncertainty");
  - students do not compute a percent error; they check "whether the accepted value falls within the range of uncertainty of
    their result";
  - classroom example: in a pendulum lab, energy values differ between points of the swing and students blame "error"; the page
    reframes the spread as measurement uncertainty, not student mistakes;
  - the "How" page (Step 3) recommends students "determine the uncertainty of each measurement" and "present their results as a
    range of possible values".
  - The ± notation ("90 ± 3 degrees") is standard but not on these two pages; a Colorado College lab manual seen in the search
    summary uses it (not read, not referenced).
- **Graded confidence words.** See § 3 (strength of claims).
- **Robot-level reading.** A turn measured by eye is "about 90 degrees"; three runs that land between 87 and 93 give "90, give
  or take 3". The student's own earlier report form ("about 45°, estimated by eye") already carries its uncertainty.

## 6. Communicating to experts and to the public

- **[vanderBles-etal-2019]** (summary only; the article was blocked, HTTP 403 and bot checks). From the search summary: a
  review in *Royal Society Open Science* 6:181870. It distinguishes uncertainty about facts, numbers and science; *direct*
  uncertainty (about the fact or number itself) from *indirect* uncertainty (about the quality of the underlying evidence);
  and gives a scale of nine ways to express direct uncertainty, from explicit denial that uncertainty exists to a full
  probability distribution. It finds some evidence that communicating epistemic uncertainty does not necessarily harm trust,
  with effects varying by person and format. A follow-up (van der Bles et al. 2020, PNAS; not read) found only a small drop
  in trust, mostly when the uncertainty was given in words rather than numbers.
- **[Feynman-1974]** (read): the honesty duty applies to scientists "and I think to laymen" (§ 2).
- **[UCMP-UndSci-tentative]** (read): reports to the public should match confidence to the strength of the evidence, neither
  overstating (hype without caveats) nor understating (presenting strong evidence as shaky). The page's toolkit asks "Is the
  scientific community's confidence in the ideas accurately portrayed?" and "How strong is the evidence?".
- **Synthesis for the auditor's distinction** (ours): to experts, give what lets them check: methods, data, the numbers with
  their uncertainty, the alternatives ruled out, and what could still be wrong. To the public, give what it means, in plain
  words, still saying how sure you are (ideally with a number), without every detail. Both are honest; they differ in detail
  and form, not in truthfulness.

## 7. Teaching evidence, and a first sketch for the Tutor (not part of the persona)

**What research says about teaching this** — [UCMP-UndSci-research] (read; studies as listed there, not read in the
original):
- "the most effective instruction in this area is explicit and reflective, and provides multiple opportunities for students to
  work with key concepts in different contexts".
- Akerson, Abd-El-Khalick & Lederman (2000): students began knowing least about "the tentative nature of scientific knowledge";
  explicit reflective activities gave the largest gains there, though many still held inadequate views.
- Khishfe & Abd-El-Khalick (2002), sixth graders: explicit discussion improved understanding of the tentative, empirical and
  creative nature of science; an implicit (inquiry-only) group did not improve; only 24 % of the explicit group reached a
  consistently accurate understanding. "inquiry alone is insufficient".
- Kang, Scharmann & Noh (2004), grades 6, 8 and 10: most students thought "Theories are proven facts", with little change by age.
- Schwartz, Lederman & Crawford (2004): a research experience plus explicit reflection improved 85 %; research alone "did little".
- Zeidler et al. (2002); Sadler, Chambers & Zeidler (2004): students often treated all opinions as equally valid and favoured
  data matching their prior opinion; younger students trusted an "official-sounding report" more.
- Lederman & Lederman (2004): ask students why group estimates differ and how confident they are.

**Implications for the later distillation** (ours, for the auditor to weigh): doing experiments does not by itself teach the
principle; a short, explicit link to what the student just did is what the research supports. That fits on-demand use: when a
student is curious after their own robot test, one or two sentences tying it to the principle are the explicit-reflective
moment. Our students (11–14) are in the age range of the Khishfe and Kang studies. The auditor's constraint stands: the
principle is never extra work for the student.

**First sketch** (a starting point for the distillation, written before this digest was complete; not in the persona, not
reviewed): `how-science-knows_card-sketch.md` in this folder. It proposes an invariant card (explain only when the student
wants it; never make it the student's work) and four ideas for an 11–14-year-old: (1) check it yourself, don't just take
someone's word; (2) you are the easiest person to fool, so write down what you did; (3) once is a hint, repeated is evidence;
(4) say how sure you are, and how far it goes. Then: reliable yet revisable (Newton and relativity); experts vs. everyone else;
and the Tutor modelling the principle in its own sentences. Its source attributions predate the reading recorded above; recheck
them when distilling.

## 8. Open points

- Read [NASEM-2019], [NGSS-AppH] (grades 6–8 statements) and [vanderBles-etal-2019] in a browser; their points here are from
  search summaries only.
- Optional: the Understanding Science replication page and cold-fusion case study, a concrete story students may like.
- Whether to mention that AI can take over much record keeping (the auditor's note): no source above covers it; the Tutor's
  learner-model records (evidence kept apart from estimates, the form of each observation) are an in-project example.
