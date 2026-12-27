# T-NEW · Does a tagged whale join some companions more than others?

**Undecided. No preference of the tagged whale is shown, and the order of the two starts does not tell who follows whom.** On the Dominica tags of 2014 to 2016 a tagged whale often begins a coda within a second after another whale begins one ([T-737](wearer-join.md)). We asked if it does so with some companions more than with others of the same exchange. In 351 opportunities with 81 joins the voices differ a little more than when their labels are shuffled (spread **14.1**, shuffles usually about 10.0, **p = .071**, the plan asked for .05). Then we looked the other way round, at voices that begin just *after* the tagged whale. It cannot have reacted to those, though they can have reacted to it. **The same kind of difference is there, and with equal baselines it is as large: 30.5 before the cue against 30.3 after it.** So some whales do start close to the tagged one more often than others, but in either order. Three readings fit equally well: some whales keep closer company, the caller labels depend on overlaps, or particular companions join the tagged whale, perhaps both sides each other.

@mozhzha-max with an AI coding agent that chose the question, wrote the plan and programs and ran them · 27 December 2026 · PR number pending · [plan, public before the score](../../experiments/join-by-voice/plan.md) ([commit](https://github.com/mozhzha-max/whales2human/commit/15e466590a258aeb4f26583df8ba9ae4305dc231)) · [output](../../experiments/join-by-voice/output.txt) · [replay](../../experiments/README.md#join-by-voice) · **exploratory: every recording was used before**

A **coda** is a short pattern of clicks. The **wearer** is the whale that carries the tag. A **voice** is one caller number of the annotators inside one exchange. A **join** is a wearer coda that begins within a second after a voice begins.

## Why

If the wearer attends to particular whales, its joins should gather on some voices, and its past joins should tell whose next coda it will join. If a busy moment or a common tempo brings the starts together, the voice should not matter once the exchange as a whole is allowed for. T-737 pooled all voices. [T-386](../failed/voice-reply.md) asked only about the voice answered last. Dolphins do react longer to a team mate ([T-2555](who-calls.md)). All encounters here are shared with T-737.

## The planned test

| | Observed | Middle of the shuffles | p | p, shuffled in blocks of six |
| --- | ---: | ---: | ---: | ---: |
| **Spread of joins between voices (decides)** | **14.10** | 10.0 | **.071** | .082 |
| Forecast "as this voice so far" less "as anybody here so far" | +1.03 nats, +0.003 for each case | −2.6 | .021 | .050 |
| Spread without 2 March 2015 | 7.01 | 4.5 | .095 | .132 |

24 exchanges on 8 dates, 204 of the 351 opportunities from 2 March 2015. By the frozen rule this is **not shown**, and too weak a test to call a large preference unlikely, so **undecided**.

**What stays possible.** Planted on the real opportunities with the real chances of a join, a preference that makes two typical voices differ 2.6-fold in odds is found in 58% of worlds (71% was expected in the plan, with a simpler model). Only a very strong one, about sevenfold (SD 2.0), gives a smaller p than ours in more than 95% ([output](../../experiments/join-by-voice/bound.txt)).

**The forecast gains almost nothing.** Knowing the voice adds 1 nat over 351 cases. It beats its shuffles because shuffled labels lose 2.6.

## Trying to break it

**Planned checks:**

| Check | Joins | Spread | p |
| --- | ---: | ---: | ---: |
| Starts 0.2 to 1 s after the cue, so not the fastest | 63 of 351 | 12.46 | .22 |
| Wrong window, starts 1 to 3 s after the cue | 56 of 351 | 16.22 | .043 (blocks .21) |
| With cues that share a click with a wearer coda | 115 of 401 | 18.61 | .012 |
| **Mirror: the wearer began in the second *before* the voice** | 83 of 468 | **30.46** | **.0015** (.0004 in the second program) |

- **The mirror is the clearest number of this page.** The plan says that a preference may be called a possible reaction of the wearer only if the mirror is quiet. It is not.
- **But the mirror is not free of reaction. The plan missed this,** and it was pointed out after the first version of this page. The wearer cannot have reacted to a voice that begins after it, but that voice can have reacted to the wearer. If particular companions join the wearer, or both sides join each other, both numbers rise together. So equal spreads do not rule out a reaction on either side. They show that a spread after the cue alone is no evidence for one.
- **The lead gets weaker where a reaction should be clearest,** without the fastest fifth of a second, and does not get weaker in the wrong window.
- **It grows with the doubtful cues.** Where two codas overlap, one click can stand in both rows, and the choice of a caller number may depend on the overlap itself.

**Chosen after the score** ([output](../../experiments/join-by-voice/posthoc.txt)):

- **Is the mirror only larger because it has a poorer baseline?** Yes, and that makes the point sharper. It cannot use the time since the wearer's last coda, because that is its outcome. With the same two inputs, recent calling by others and by the wearer, both directions give the same: **30.30 after the cue and 30.46 before it** (p .0002 and .001). The wearer's own clock then takes away half of the first number. So voices differ mostly in *when* in the wearer's cycle they call.
- **The verdict stands near its line.** The plan's words "ridge penalty 1" can be read in two ways. The program that was public before the score puts 1 on b²/2 and gives p = .071. With 1 on b² it is .042, and without a penalty .190. With .042 the plan's rule would read "preference shown", and the mirror would then name it shared company in the words of the plan, which left out companions that join the wearer.
- **Is it simply the busiest voice?** Partly. The voice with most opportunities has 66 joins against 57.0 expected, all the others 15 against 24.0. In the mirror it is 64 against 52.1.
- **Are the same voices ahead in both directions?** Not clearly. 31 voices lean the same way and 12 the opposite way, p .10.

**Counterexamples.** On 31 March 2015 and 12 April 2016 there is no join at all in 25 opportunities. In exchange 43 of sw061b the busiest voice has 2 joins of 13, fewer than expected (3.8).

## What this does not show

- **Nor does it show that nobody reacts.** Shared company, labels that depend on overlap, companions that join the wearer selectively, and joining on both sides all predict what we see.
- **The strongest limit is the caller number.** Voices are labels that annotators gave from a single tag, not whales known in another way. On tags with public sound the wearer's label behaves like one of loudness ([known faults](../../tools/known-faults.md)). If a number depends on overlap or loudness, voices can differ without any whale preferring another.
- Nothing says that the wearer heard a cue late enough to use it. The order on the wearer's tag is only the order of arrival there.
- In the mirror a wearer coda is nearly always still sounding when the voice begins. Only 5 of the 83 cases remain without those. So it compares overlaps with overlaps, and says nothing about voices that begin after the wearer has finished.
- One date supplies 58% of the opportunities, and the tags of one day hear some of the same exchanges. The shuffles treat exchanges as separate.
- A preference of twofold or less would be missed more often than not.

## Next test

Two tagged whales that call to each other and a third caller nearby, each named without loudness, for example by direction. Then ask whether the wearer's joins gather on one partner *after* that partner's sound has arrived and more than *before* it, and the same for the partner on its own tag. With both whales tagged, each side's reaction can be scored apart. With one tag the mirror mixes the partner's reaction with shared company. Still, any test of a "favourite" caller needs it: without it these data would have looked like a lead.

## Checks

- **Order of work.** Plan and program were pushed in `15e466590` before any join was counted by voice. The scoring rules did not change afterwards. A line that prints the expected joins was changed before the push.
- **A second program** ([check.py](../../experiments/join-by-voice/check.py), [output](../../experiments/join-by-voice/check.txt)) was written from the plan's text by a separate agent session that saw neither the first program nor a result. It gets the same 878 and 351 opportunities, 24 exchanges, 81 joins, spread 14.095, gain +1.034 and mirror 30.462, and p = .069. It found the two readings of the penalty. That is a check of the arithmetic on the same data and not a replication.
- **Coverage.** The table may lack codas. An opportunity needs a wearer coda in the last 60 s, so silence far from any marked call is never counted as a refusal. A missed wearer coda inside an exchange would still count as no join.

Data: Assayag, Gero, Paradise and Diamant (2026), [S19A](../../SOURCES.md#s19a-retagged-deployment), field recordings by the Dominica Sperm Whale Project. Codas listed on two tags: @lemonleks, [T-3074](../../tools/coda-pairs.md). Joining: @Takexito, [T-737](wearer-join.md). No rows of the table are included.
