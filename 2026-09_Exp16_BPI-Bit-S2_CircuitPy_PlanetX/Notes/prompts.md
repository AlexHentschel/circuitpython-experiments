# Kick-off prompts

## Display library and beyond

we are getting back to Exp16. Internalize the broader context, experiment, structure of notes, working guidelines and preferences, writing guidelines, audience nuances for public vs maintainer comments, and managing human time rating the domain of diminishing returns.

Important:
* when you work on files, check the latest version which might potentially contain some edits from me.  Assume that I have applied those changes with a specific purpose, which might be imprecise reflected by the edit. Don't just change things it back discarding my edit. When I make a change, don't just revert it or overwrite it. Analyze my change what I want to achieve with the change, then work on top of my latest version and refine on top of my change. 
* analyze my wording suggestions; they are not to specific instructions on how to word things. Instead analyze them regarding what I want to convey or potentially address with my edit. Use my intention as the basis for your wording and edits. 
* keep documents and internal notes updated


The current review is pending for stage 5 (`code_stage5.py`). Alex, 2026-12-30: the `lib/planetx/motor.py` and `lib/planetx/neopixel.py` reviews are done. Do not reopen them unless he asks. The display library (`lib/display`) is context for later polish, especially cancelling an ongoing operation by acquiring the display and issuing a new token.



## Adressing changes

I tried to address your suggestions. Fix typos right away and flag significant framing and presentation issues (please print improved versions here in the chat, printing the paragraph before and after with changes highlighted in bold)


## Prioretize where to spend human time on, also in terms of reporting in your messages and consider diminishing returns

In conversations with me, please focus on what matters to spend human time on; you have been making autonomously good informed decissions based on analysis and also considering the risk and impact of deciding aspects incorrectly and weighing this with spending human time. Some aspects have no clear better route upfront or none that can be identified with reasonable cost upfront (consider that too); empirically this is often the case if the considered routes for moving forward are roughly comparably good (based on the incomplete upfont information known or knowable with reasonable effort)

Track whether and when we enter the domain of diminishing returns and adjust what you bring up or how deeply you engage on what topic (also length of answers you provide on a particular aspect, which take human time to read) so we don't go down rabbit holes investing time into aspects that make no noteworthy difference. You may also remind me when we are in the domain of diminishing returns.

## auto-continuations after hitting token limits

as part of the kickoff execution prompt, instruct the executor to schedule a one-time continuation prompts (in case ongoing work was interrupted when hitting the 5-hour token limit) for 12:55pm local time and 4pm today. If the work is till going (token limit not hit) or the work concluded, this should be a no-op. Include measures to prevent MAcBook from going to sleep (it is hoocked up to power). 

# Notes and communication

* Very briefly, present a self-contained overview of what you would recommend. Present self-contained so a human can understand without knowing your internal knowledge or persona or records. 



Differentiate: 
* You sould maintain internal notes, experiment logs and records that are detailed and structured such that a cold AI can easily onboard and continue where you have left of. The information should be structured for easy discoverability, the cold-AI deciding what and how much to read further depending on its task and context. Your notes should allow for reproducability, so include versions of software stacks etc. Your notes are entirely for AI consumption unless explicitly specified by me otherwise. 
* In your communication with me [Alex, the human], present self-contained and on a higher-level so a human can understand without knowing your internal knowledge or persona or records. When communicating directly with me, avoid references and jargon from your internal documentation
* When working with me track whether and when we enter the domain of diminishing returns and remind me of that so we don't go down rabbit holes investing time into aspects that make no noteworthy difference. Differentiate between human time (expensive) and AI time spent (relatively cheap). 
