# 08: Open questions and next experiments

## Open questions

1. **Owner only?** Should NEXUS answer only its owner, like Personalized Hey Siri? Today a guest's call is "unsure"
   and goes to the speech check. Answering yes would let "Drop" act on the voice when the word is merely unclear.
2. **Real-world separation.** How well does the word ratio separate the owner's real calls from the TV and room talk
   on the real microphone, at a distance and with a fan running? This is unknown until the shadow day.
3. **Voice score on wake candidates.** November's measurements used longer clips. A lone "Nexus" is about 0.6 s of
   speech, so the speaker vector may be weaker on it.
4. **Take drift.** The microphone, the room and the owner's voice through the day all change. Should accepted calls
   update the takes, as Apple's implicit enrollment does, and how do we stop a false accept from poisoning them?
5. **Which local engine to run inside NEXUS** (method #3): the `small_streaming` setting currently loads the medium
   model files, so speed and memory need measuring on the intended size.

## Next experiments, in order

1. **Owner's takes:** record ten takes, then check that their spread is similar to the synthetic voices'
   (0.13-0.15 after z-scoring).
2. **Shadow day:** collect and label every `[WAKE-LOCAL]` line. Report, for each verdict, how many real calls and how
   many false wakes it covers, with uncertainty.
3. **Keyword spotter** (method #2): time it, then add its score to the shadow line and compare.
4. **TV test:** an hour of TV and video at normal volume. Count verdicts among the false candidates.
5. **Guest test:** another person says "Nexus" 20 times. All 20 must be "unsure" or "wake", never "drop".

## Measures that would show the work is done

- Zero real calls ignored when Groq is used up.
- False wakes at or below the current level, with no cloud check in the loop.
- The decision is made within 50 ms of the wake word ending.
