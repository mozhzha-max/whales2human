# Plan: does a tagged whale join some companions more than others?

Written on 27 December 2026, before any join was counted by voice. Owner @mozhzha-max, with an AI coding agent that chose the question, wrote the program and runs it. **Exploratory: every recording here has been used many times**, so nothing on this page can become a replication.

## Question

On the Dominica tags of 2014 to 2016 the tagged whale (the *wearer*) begins a coda within a second after another whale's coda begins about 2.5 times as often as its own rhythm predicts ([T-737](../../theories/current/wearer-join.md)). Nobody has shown that it reacts to what it hears. Shared busy moments explain a good part ([joining summary](../../theories/current/joining-summary.md)).

**Within one exchange, does it matter whose coda it is?** And does the voice that the wearer has joined so far tell whose next coda it will join?

- **Attention to particular whales.** The wearer joins some voices more than others, and its past joins with a voice forecast the next one.
- **A shared moment or a common tempo of the exchange.** Any voice that starts at a busy moment is joined. Once the exchange as a whole is allowed for, the voice adds nothing.

**Closest results, shared encounters, distinguishing observation.** T-737 counted the same joins on the same 14 dates and pooled all voices. [T-386](../../theories/failed/voice-reply.md) asked whether a coda with the pulse interval of the *last answered* one brings a reply within 3 s, and failed. [T-2555](../../theories/current/who-calls.md) shows that dolphins react three times as long to a team mate's call as to another ally's. The injected-response tests ([T-1816 and others](../../theories/current/injected-response.md)) say that they do not cover caller-specific responses. The new observation is the number of joins of each voice inside one exchange, against the other voices of the same exchange. All encounters are shared with T-737.

**What it can settle.** No check of the progress bar. It can say how strong a personal preference in joining may still be on these tags.

## Data

- [S19A](../../SOURCES.md#s19a-retagged-deployment), SHA-256 `17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856`. Columns `Tag`, `TsTo`, `nClicks`, `ICI1` to `ICI40`, `Focal`, `Bout`, `Whale`. Dates come from the day number in the tag name.
- [tools/coda-pairs.csv](../../tools/coda-pairs.md), only to find codas credited to the wearer on two tags.
- `Focal` = 1 is the wearer. sw133b has no `Focal` and is left out. A **voice** is one value of `Whale` inside one `Tag` and `Bout`, because the numbers begin again in every conversation ([known fault](../../tools/known-faults.md)). An **exchange** is one `Tag` and `Bout`. All tags count, since each wearer is another listener. Voices are the annotators' labels, not proven whales.
- A coda's clicks are `TsTo` plus the running sum of its gaps, up to the first gap of 0 and at most 41 clicks. Its end is the last of these clicks.

## Opportunities

An **opportunity** is a non-wearer coda (the *cue*) with its first click at time t on the wearer's tag. It is used if all of these hold:

1. It has three clicks or more.
2. A wearer coda began at or before t. All wearer codas that began at or before t ended before t, the latest of them at most 60 s before.
3. No other non-wearer coda of the tag began in [t − 1 s, t], so a join has one cue.
4. Neither the wearer coda that began last at or before t nor the next one is credited to the wearer on two tags (102 rows).
5. No click of the cue lies within 5 ms of a click of any wearer coda of that tag ([shared clicks](../../theories/current/double-marks.md)). This can remove a true join, never add one. The score is repeated with these cues.

The rules are applied in this order, and [exposure.txt](exposure.txt) counts what each removes.

**Join:** a wearer coda begins in (t, t + 1 s].

**Scored exchanges:** those where at least two voices have at least two opportunities each. That gives **24 exchanges with 351 opportunities on 8 dates**, 204 of them on 2 March 2015. This count was made without looking at joins.

## The baseline

The chance p of a join from what is known at t, by logistic regression on the opportunities of **all other dates** (single-voice exchanges included, 878 opportunities in all). Inputs: g = ln(seconds since the wearer's last coda ended + 0.5), g², ln(1 + non-wearer starts in [t − 10 s, t)), ln(1 + wearer starts in [t − 60 s, t)), and whether a non-wearer coda ended in [t − 2 s, t). Inputs are standardised on the training dates, ridge penalty 1 on the slopes, 10⁻⁶ on the constant.

## Two measures

**Spread (decides).** In an exchange let f = joins / sum of p. A voice v with J joins expects E = f · (its sum of p). The spread is the sum over voices and exchanges of (J − E)² / (E + 0.5).

**Forecast (reported beside it).** Before each opportunity, with j and e the joins and sum of p so far, of the exchange (r = (j + 2) / (e + 2)) and of this voice (s = (j_v + 2 r) / (e_v + 2)): the forecast "as anybody here so far" is min(0.95, p·r), the forecast "as this voice so far" is min(0.95, p·s). The gain is the difference of their log scores, in nats. Nothing is fitted. All earlier joins are known by then, because cues are more than a second apart.

**Chance.** The voice labels are shuffled among the opportunities of an exchange, 4,999 times. Joins, times and p stay. The p-value is the share of shuffles that reach the observed value, the observed one included. Because voices may be active at different stretches of an exchange, a second shuffle works only inside blocks of six neighbouring opportunities, with a random first cut.

## Rule

- **PREFERENCE SHOWN** if the spread has p ≤ .05, p ≤ .10 with blocks, the forecast gain is above 0, and without 2 March 2015 the spread is still above the middle of its shuffles (p < .5).
- **LARGE PREFERENCE UNLIKELY** if it is not shown and planted preferences of SD 1.0 give a smaller p than the observed one in at least 95% of 200 worlds (`--bound`).
- **UNDECIDED** otherwise.

## What this can detect

Before scoring, joins were planted on the real opportunities ([power.txt](power.txt)). Each voice got a factor exp(N(0, SD)) on its odds of being joined, each exchange a factor of its own (SD 0.5), and a join had a chance of about 0.2. The spread has p ≤ .05 in:

| SD between voices | Two typical voices differ in odds by | Found, spread | Found, forecast |
| ---: | ---: | ---: | ---: |
| 0 | 1 | 3% | 4% |
| 0.4 | 1.5 | 14% | 13% |
| 0.6 | 1.8 | 39% | 42% |
| 0.8 | 2.1 | 50% | 49% |
| 1.0 | 2.6 | 71% | 70% |
| 1.3 | 3.5 | 92% | 93% |

100 worlds each, so ±10 points. **Only a strong preference can be found, of about the size seen in dolphins.** A miss leaves a preference of twofold or less open. That is worth one look, because the question has not been put and a strong habit would change what a listener test should ask. The smallest useful effect is therefore the 2.6-fold one. On eight dates, one of which holds 58% of the opportunities, the answer is about these exchanges and not about the species.

## Trying to break it, fixed now

- **Each date alone, and without each date.**
- **Too fast to be heard and answered:** joins 0.2 to 1 s after the cue only.
- **Wrong window:** wearer starts 1 to 3 s after the cue. A voice that is merely active when the wearer is active would show here too.
- **Mirror.** Did the wearer begin in [t − 1 s, t), before the cue? The wearer cannot have heard that cue. If particular voices also stand out here, the preference is one of company or of labelling, not of reaction. Opportunities: non-wearer codas that meet rules 1, 3 and 5, with the last wearer start before t at most 60 s earlier and not credited twice. Baseline inputs: ln(1 + non-wearer starts in [t − 10 s, t)) and ln(1 + wearer starts in [t − 60 s, t − 1 s)). A preference that is shown is called a possible reaction only if the mirror's spread has p > .10. Otherwise it is called shared company.
- **With cues that share a click.** Annotators who meet an overlap may give it another voice number. If the spread appears only with these cues, it is a matter of labels.

## Seen before the score

Published totals of T-737 (joins by date and tag, all voices together). For this plan: numbers of codas by tag, exchange and voice, and the counts in exposure.txt. The program was tried on wearer codas moved by random amounts of up to 9 s each, which destroys real joins. No join was counted by voice.

I expect no preference shown.

## Independent check

A second program, written from this text by another agent session that has not seen the first program or its result, recounts opportunities, joins, spread and gain. Differences are reported.
