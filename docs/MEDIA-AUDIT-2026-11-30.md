# School media audit — 30 November 2026

Seven reviewed entries were added to `seed/school-media.json`: two admission-event replays, one permanent online information-day page and four virtual tours. School IDs were matched against all 478 records in `docs/data/pilot.json`. The list is a bounded initial selection, not a claim that the remaining schools have no online media.

## Evidence and classification

| School | Kind | Official evidence and check | Date treatment |
| --- | --- | --- | --- |
| Pui Kiu College (`edb-560553`) | Replay | [School article](https://www.puikiu.edu.hk/tc/news_detail.php?id=380) describes the completed secondary admission briefing and explicitly offers its recording. The linked [YouTube recording](https://youtu.be/yaWaOeKNoIg) resolves to a readable video page identifying the 2024 secondary admission briefing. | The article explicitly states 13 January 2024 as the event date. This is historical admission information. |
| Ma On Shan Tsung Tsin Secondary School (`edb-190772`) | Replay | [School homepage](https://www.mosttss.edu.hk/tc/) explicitly links a livestream replay. Its [replay page](https://www.mosttss.edu.hk/tc/album-details.php?cid=2&id=313&wid=69) was read in a browser and embeds YouTube video `6W1aIeTQ78Q`. The homepage separately links the same admission video in its school channel. | The page displays 6 December 2025. The seed leaves `event_date` absent because the displayed page date alone is not independent proof of the event date. |
| SKH Tsoi Kung Po Secondary School (`edb-170658`) | Virtual open day | The [official online information-day page](https://www.tkp.edu.hk/web/information/infoday/) contains a substantive set of embedded videos covering school education, parent and student sharing, and a specifically labelled 360-degree tour. This is an online information resource rather than a generic promotional clip. | No event date is published on the reviewed page. No 2026 event date was invented. |
| CPC Yao Dao Secondary School (`edb-560499`) | Virtual tour | The [school briefing page](https://www.cpcydss.edu.hk/infodayinfo/) links its [school-hosted tour](https://www.cpcydss.edu.hk/virtualschooltour/). Browser inspection rendered a full courtyard/entrance panorama, position label and facility navigation. | Tour capture/publication date unknown. The 5 December 2026 briefing date on the source page is not assigned to the tour. |
| Tack Ching Girls' Secondary School (`edb-170852`) | Virtual tour | [Official page](https://www.tackching.edu.hk/tc/news_detail.php?id=917) provides VR instructions and links the [school-labelled Matterport showcase](https://my.matterport.com/show/?m=n4Bf6GgvJZE). Browser inspection displayed the correct school's branded entrance photograph and showcase splash. | The article displays 12 January 2026; this is not treated as a tour capture/event date. |
| Marymount Secondary School (`edb-512869`) | Virtual tour | The [school homepage](https://www.mss.edu.hk/en/index.php) links the [hosted tour](https://vt.bds.hk/mss/index.htm). Browser inspection rendered school grounds and a student guide, with an audio-choice overlay. | No tour event/capture date published. |
| Ma On Shan Tsung Tsin Secondary School (`edb-190772`) | Virtual tour | The [school homepage](https://www.mosttss.edu.hk/tc/) links its [Activity Hub tour page](https://www.mosttss.edu.hk/tc/album-details.php?cid=2&id=404&wid=69), which embeds [Matterport model `xWRHm98vZjD`](https://my.matterport.com/show/?m=xWRHm98vZjD). Browser inspection displayed the correctly branded activity-hub photograph and tour splash. Scope is the Activity Hub rather than the entire campus. | The school page displays 12 October 2026, which is not assumed to be a tour capture/event date. |

## Access and limits

Existing roster and monitor data were searched first. Public search discovered official candidates; each school was then checked through one initial official page, followed only by relevant linked destinations. Pages were read through the web tool, and JavaScript-only media were checked in a dedicated isolated browser context. No login, CAPTCHA workaround, cookies, tokens or access-control bypass were used. No 403 or 429 response was encountered during these selected checks; the Heep Yunn verification page was not bypassed.

The reviewed school pages and linked tour entry screens are available. This audit does **not** certify end-to-end video playback, every panorama hotspot, or continued availability after the verification date. Some YouTube embeds displayed blank in the audit browser, and the web reader could not fetch some video URLs. The seed therefore links the readable school page and records the school as its source, rather than claiming playback was tested. Tack Ching and MOSTT Matterport checks reached correctly branded tour splash screens; their complete walkthroughs were not tested. School media remain on their original hosts; nothing was copied or republished.

## Excluded or unresolved candidates

| Candidate | Result |
| --- | --- |
| Shau Kei Wan Government Secondary School — [official Virtual Tour page](https://www.sgss.edu.hk/virtual-tour) | Excluded. Browser inspection reached embedded Matterport model `oEoHpi4DAaw`, which displayed “Oops, model not available.” An official page title alone was not accepted as a working tour. |
| Heep Yunn School — [Form 1 admissions](https://www.hys.edu.hk/en/admission/form1admissions/) | Excluded. Held data and official search results describe a registration-based virtual information day on 10 October 2026, with a limited streaming window. A current public replay was not verified. Direct reading reached a verification interstitial; no further attempt was made. |
| Tsung Tsin Christian Academy — [Info Day page](https://www.ttca.edu.hk/infoday) | Unresolved. Readable official page says the 25 October 2026 principal's talk will be available online from 9 November, but the reviewed page did not expose a corresponding recording link/player. A promise of availability is not accepted as a verified watch destination. |
| Creative Secondary School — 2024 Showcase | Excluded from this schema. Held data identify an event-highlights video, explicitly not a full admission talk replay. A promotional/highlights clip was not relabelled as a virtual event. |
| SKH Tang Shiu Kin Secondary School — [School Virtual Tour](https://www.tsk.edu.hk/school-virtual-tour-1) | Unresolved. Readable official page embeds YouTube `eayjQefUfb8`; direct video fetch failed. Kept out pending a readable video/poster check beyond the page heading. |
| Tin Ka Ping Secondary School — [Campus Life](https://web.tkpss.edu.hk/v3/00_about/campus.htm) | Unresolved. Search shows a virtual-tour section, but the web reader returned a cache miss. No successful page/player inspection; not added. |
| Cheung Chuk Shan College | Unresolved. An official indexed admissions guide references a historical information-session recording, but no current readable watch page was verified. Not added from a screenshot description or guessed URL. |
| Jockey Club Government Secondary School | Unresolved. Official search result advertises a virtual tour; direct homepage read returned a cache miss. No inspected player destination; not added. |

## Validation

The JSON was parsed, required fields and kinds checked, IDs checked for uniqueness, and all seven `school_id` values matched against the 478-school roster. All media dates are verification dates unless the separate `event_date` field is present. Unknown tour dates remain unknown.
