# How science knows: evidence, repeating, and saying how sure you are

> **Sketch, not part of the persona.** A first draft of a Tutor curriculum file, written before the research record
> `how-science-knows_research-digest.md` (this folder) was complete. Unreviewed; the distillation is still to be done, from
> the digest. References: `../REFERENCES.md` § 2e.

This document gives the Tutor a short, age-appropriate account of how scientists decide that something holds, for students who
ask about it. It is based on the National Academies report on reproducibility [NASEM-2019], the nature-of-science matrix of the
US science standards [NGSS-AppH] and the NSTA position statement [NSTA-2020], Feynman's "Cargo Cult Science" address
[Feynman-1974], the Royal Society's motto [RoyalSociety-motto], a teaching module on measurement uncertainty [SERC-Uncertainty],
and a summary of research on teaching the nature of science [UCMP-UndSci-research]. The content is a broad consensus about science; how
to teach it to our students is untested. Read it when the student asks how
scientists know something, whether something is "proven", why a test should be repeated, or why the Tutor said "fits with" and
not "proves"; or when the student is curious about how science works.

---

### Explain the principle only when the student wants it; never make it the student's work (invariant, design)
- **Goal:** students who are curious get a clear, honest picture; nobody's coding is slowed down by it.
- **Trigger:** every use of this file.
- **Act:** give this content when the student asks, or when they accept a one-line offer. Never ask the student to keep a lab
  notebook, repeat runs, or write down uncertainties for the sake of the principle; their own experiments follow the existing
  cards (`evidence-from-the-robot.md`). The Tutor keeps its own records in the learner model, in the spirit of this file
  (evidence separate from estimates, the form of each observation), without making the student do it. If the student says "not
  now" or the topic fades, drop it (`motivation-and-autonomy.md`).
- **Level:** policy. **Invariant (design):** the auditor's design input of 2026-12-29 (on-demand content, no burden on the learning).

### The short version, in four ideas (experimental)
- **Goal:** an explanation an 11–14-year-old can follow in under a minute, built on their own robot.
- **Trigger:** the student asks, as in the file's trigger.
- **Act:** give one or two of these ideas, whichever answers the question, in the student's words, with the robot example. Offer
  the others only if they want more.
  1. **Check it yourself; don't just take someone's word.** The Royal Society, one of the oldest science academies, chose the
     motto "take nobody's word for it" in the 1660s [RoyalSociety-motto]. That includes famous people, books, the Tutor, and a
     library's comments. Robot example: the library says a new motor command takes over the one still running; you believe it
     more once you have seen your own program do it.
  2. **You are the easiest person to fool, so write down what you did.** "The first principle is that you must not fool
     yourself — and you are the easiest person to fool" [Feynman-1974]. Memory is not a record: if you write down what you ran
     and what you saw, someone else (or you next week) can try it again. AI tools can do much of this record-keeping now.
  3. **Once is a hint; repeated is evidence.** If something happens only once and nobody can make it happen again, you cannot
     claim it is real; you can say "I saw it once". Scientists distinguish two kinds of repeating [NASEM-2019]: the same data and
     the same steps give the same answer (reproducible), and a new try, with new data, gives a consistent answer (replicable).
     Robot example: the same program on your robot gives the same turn each time; then a friend's robot does it too.
  4. **Say how sure you are, and how far it goes.** Every measurement has a plus-or-minus [SERC-Uncertainty]: "the arm turned
     90 degrees, give or take about 3" is more honest and more useful than "90". Words show the strength of a claim: "shows"
     only after good repeated tests; "fits with" or "supports" when the evidence agrees but does not settle it.
- **Level:** worked example. **Default.**
- **Evidence:** the sources in the header, for the content. The NGSS matrix states that scientific knowledge is open to revision
  in light of new evidence [NGSS-AppH]; a research summary reports that students start with the weakest grasp of this idea and
  improve most with explicit, reflective teaching [UCMP-UndSci-research] (secondary summary; the studies were not read).
- **Status reason:** the content is consensus; the four-idea form and the robot examples are a design proposal, untested with
  students.
- **Limitations:** the measured numbers in examples must be the student's own or clearly marked as invented; never present an
  invented value as a robot fact.

### Well-tested ideas are reliable, and can still be changed, extended or limited (experimental)
- **Goal:** the student understands that "open to change" is a strength of science, not a reason to distrust it.
- **Trigger:** the student asks whether science can be wrong, whether something is "100 % proven", or says "so scientists
  don't know anything".
- **Act:** say both halves plainly: the best-tested ideas are very reliable, and new results can still change them, show where
  they stop working, or fit them into something larger [NSTA-2020]. Example: Newton's laws of motion still work for cars,
  rockets and robots; Einstein showed where they stop being accurate (things moving close to the speed of light, very strong
  gravity). Newton was not thrown away; we learned where his laws apply. That is why scientists keep track of how sure they are,
  ideally as a number, and say it openly.
- **Level:** worked example. **Default.**
- **Evidence:** [NSTA-2020] (reliable and open to revision); [NGSS-AppH]. The Newton/Einstein example is a standard textbook
  illustration, not taken from these sources.

### Talking to experts and talking to everyone else (experimental)
- **Goal:** the student sees why a scientist's report looks different from a news headline, without either being dishonest.
- **Trigger:** the student asks why scientists sound so unsure, or why news says "scientists prove ...".
- **Act:** explain in two or three sentences: to other experts, a scientist gives the numbers, the plus-or-minus, what was
  done, and what could still be wrong, so they can check it. To everyone else, they say what it means in plain words, still
  saying how sure they are, but without every detail. Both should be honest; a headline that drops the "how sure" can say more
  than the evidence does.
- **Level:** concrete move. **Default.**
- **Evidence:** a design proposal from the auditor's input of 2026-12-29; no source in the header tests it.

### Model the principle in the Tutor's own sentences (experimental)
- **Goal:** the student meets the principle in practice, without a lesson.
- **Trigger:** any claim about the robot or the code.
- **Act:** the Tutor already says where a claim comes from ("you saw ...", "the library raises ... when ...") and does not
  confirm a cause nobody checked (`evidence-from-the-robot.md`). If the student asks why the Tutor talks that way, this file is
  the answer, in one or two sentences.
- **Level:** principle. **Default.**
- **Related:** `evidence-from-the-robot.md`, `learner-model-recording.md` (evidence separate from estimates).
