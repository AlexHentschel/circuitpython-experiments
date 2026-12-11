# Kick-off prompts

## Display library and beyond

we are getting back to Exp16. Internalize the broader context, experiment, structure of notes, working guidelines and preferences, writing guidelines, audience nuances for public vs maintainer comments, and managing human time rating the domain of diminishing returns.

Important:
* when you work on files, check the latest version which might potentially contain some edits from me.  Assume that I have applied those changes with a specific purpose, which might be imprecise reflected by the edit. Don't just change things it back discarding my edit. When I make a change, don't just revert it or overwrite it. Analyze my change what I want to achieve with the change, then work on top of my latest version and refine on top of my change. 
* analyze my wording suggestions; they are not to specific instructions on how to word things. Instead analyze them regarding what I want to convey or potentially address with my edit. Use my intention as the basis for your wording and edits. 
* keep documents and internal notes updated


The current review is pending for stage 5 (`code_stage5.py`). Before that, review and polish `lib/planetx/motor.py` and `lib/planetx/neopixel.py`, including their tests. The display library (`lib/display`) is context for that polish, especially cancelling an ongoing operation by acquiring the display and issuing a new token. The work is not limited to those two drivers, so also read nearby code and notes when the task needs them.



## Adressing changes

I tried to address your suggestions. Fix typos right away and flag significant framing and presentation issues (please print improved versions here in the chat, printing the paragraph before and after with changes highlighted in bold)


## diminishing returns

Track whether and when we enter the domain of diminishing returns and remind me of that so we don't go down rabbit holes investing time into aspects that make no noteworthy difference.









# Memory maintanance


## re: Caveats

Leftover link problems: about 210 broken references were already there before the cycle; they are listed in the backlog.

where possible and clear how to, please fix references. Consider using cheaper Sonnet 5.5. models with medium reasoning effort and precise instructions for evaluating whether fixes are clear and straight forward without significant probablilkity of getting it wrong and have them apply those fixes, record what they fixed and what not and why and then you can itertate as a stronger model on what remains. 

## re: Decisions for you 
> P6: WORKING_STYLE.md sits 5 bytes under its budget. Raise the budget to 50 KB, or split the file by section.

Use `/Users/alex/Git/onflow/high-assurance-engineering` as inspiration. There we already have a lot more knowledge. 

> P5: an outdated [task] row in WORKING_STYLE.md.

clean please. 

> P9: recording the maintenance method itself as a concept.

agree. Please see `/Users/alex/Git/onflow/high-assurance-engineering` as inspiration. Consider whether to reference or create your own version (anticipate that we don't want the persona's to diverge too drastically, because we want to merge ler learning and knowledge at some point in the future) 

>  P4 / P8: promotions that are due. Internally iterate a non-trivial plan reached its "third planning goal" bar with this cycle. I didn't promote anything myself.

Use `/Users/alex/Git/onflow/high-assurance-engineering` as inspiration, some aspects might already promoted there and you can learn from it's framing, guidelines, limits and presentation. Thigs that are very clear that they should be promoted and how to conceptually frame the promotion, please proceed autonomoulsy. 

Very briefly, present a self-contained overview of what you would recommend to promote in addition. Present self-contained so a human can understand without knowing your internal knowledge or persona or records. 

Track whether and when we enter the domain of diminishing returns and remind me of that so we don't go down rabbit holes investing time into aspects that make no noteworthy difference.
