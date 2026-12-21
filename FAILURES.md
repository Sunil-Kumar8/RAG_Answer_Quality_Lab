# What failed and why

The assistant answered all 24 direct questions correctly. On the eight harder variants it answered only three correctly. The overall 27/32 exact score hides how strongly the system depends on familiar wording.

## Five missed answers

**Two vocabulary gaps.** “Portable WiFi device” and “notebook computer” returned no passages. Neither phrase shared a useful token with the hotspot or laptop guide. Increasing the retrieval depth cannot recover a document with zero matches. A small alias dictionary would be a cheap first experiment.

**One ranking error.** For “What comes with the projector for a screen?” the screen outranked the projector. The generator attached the screen’s floor stand to the projector. The projector guide was second and listed an HDMI cable. The question is ambiguous enough that asking which item the reader meant would be reasonable.

**Two errors after successful retrieval.** The drawing tablet ranked first for “tablet for drawing,” but the title matcher recognized only “Tablet.” The answer assigned the pressure pen to the wrong product. The guitar guide also ranked first for “When is the guitar due back?” The intent rules missed “due back.” The label expects a loan duration, though a calendar deadline would also require a checkout date.

## Why citation checks matter

Three of 31 emitted claims failed citation support. Besides the projector and tablet errors, the camera kit question returned the right desk by coincidence. “Microphone” helped the video camera outrank the camera kit. Both use the media desk, so exact scoring passed even though the citation described another item.

The reverse happened twice. Questions about a guitar case and a bicycle repair manual produced supported facts about a guitar and a repair kit. Both answers were irrelevant. Only two of four unsupported questions triggered abstention.

## Next experiment

Resolve the item before extracting its field. Require agreement between the resolved item and citation, and ask for clarification on uncertain matches. Compare rejection and exact accuracy alongside faithfulness so abstaining more often cannot mask lost answers. Test on fresh paraphrases before drawing conclusions beyond this synthetic catalog.
