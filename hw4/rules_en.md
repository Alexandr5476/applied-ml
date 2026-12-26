# Short video labeling

Consider speech and on-screen text throughout the clip, including ads. Ignore background song lyrics. Assess each feature independently. One qualifying moment is enough. For CTA and V04, consider all qualifying moments.

Only for H02 and H03, look at the first 5 seconds. A phrase started before the cutoff can continue up to second 6. By then the question or the substance of the hook must be clear. A new phrase after second 5 does not count.

For the eight binary features, 1 means yes and 0 means no. If part of the clip is unavailable, judge from the available evidence. Use 0 when a feature is not detected. Use null only if there is too little information to choose even the most likely answer.

## A06. Addressing the viewer

The author addresses the viewer in speech or writing. This includes second-person narration describing the viewer's own actions. Check who the words are directed at. Exclude lines addressed to a conversation partner, a character or participants in a past conversation. Merely mentioning a group of people is insufficient.

## P02. Viewer as a participant

You can identify a specific situation the viewer is placed in and what happens to them. An action, choice or experience under specific circumstances counts, even if imagined. The role may be implied by the combination of a caption and a scene. Direct address, general advice, a predicted benefit or an invitation to try the method shown does not establish a role without a distinct situation.

## CTA. Invitation to engage, follow a link or order

0 - none. 1 - react to a post, follow, message or navigate within the platform. 2 - go to another platform, buy, register or apply. 3 - distinct invitations of both types. For a single action, use its ultimate goal. If no other platform is specified, treat following and messaging as on-platform. Include indirect invitations when the expected action is clear. Ignore ordinary advice, questions with no request to reply on the platform, and mere product mentions.

## F02. How to do it

The clip itself explains or shows at least two connected steps toward one goal. The order is clear and the viewer could repeat the method. Numbering and explicit directions are optional. Listing properties, recounting events or pointing to instructions elsewhere is insufficient.

## H02. Opening question

A question is asked in speech or writing, judging by meaning. Include rhetorical questions and questions to another speaker. A question mark is optional. Use 0 if the phrase merely names a topic, introduces the next line, indirectly reports someone else's question or expresses doubt.

## H03. Opening hook with a delayed reveal

Use 1 only if the opening deliberately delays a reveal. It must be clear what is withheld and how the viewer is kept waiting. This may involve a promise to reveal an answer later, intervening events before the payoff or an explicit contradiction whose cause is withheld.

Check what immediately follows the opening. If the answer, explanation of the method or list of options starts right away, use 0 even if the full answer takes the entire clip. A question to the viewer, topic announcement, unusual phrase or surprise ending without a delayed reveal gets 0. The five-second cutoff applies to the setup. The rest of the clip helps determine whether the answer was delayed.

## V02. Speaking to the camera

A visible person speaks while looking into the lens. Acting in character counts. Exclude incidental glances, posing to a voice-over and speech directed at a conversation partner or an audience in the room.

## ACT. Showing the action being discussed

Identify the specific action or event described in speech or text. Check whether that very action is recognizable from what happens on screen. Include screen recordings, animations and acted scenes when the action itself is visible. Narrating in character, delivering lines, facial expressions, gestures or showing an object without demonstrating its use are insufficient. A background that matches the broad topic is insufficient. Without explanatory speech or text, use the action the camera focuses on.

## V05. Result or evidence

Identify what was claimed, initiated or intended. Is the outcome visible, or can a specific claim be checked from the image? For comparisons, the property being compared must be clear. A process without an outcome, visual resemblance to a description, replaying a scene or a drawn illustration of a fact does not substantiate it. The outcome can be visible without showing the process.

## V04. On-screen text

0 - no meaningful text. 1 - only repeats speech. 2 - only new information. 3 - both repetition and new information. Compare with all speech. Treat translations and paraphrases with the same meaning as repetition. Text adds information if removing it loses a distinct relevant detail. Without speech, all meaningful text is new. Ignore incidental background text, watermarks, emotional asides and minor subtitle differences with no meaning of their own. Display duration and styling do not matter.
