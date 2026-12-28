"""Every line in the prologue, in order.

(name, pause, speaker, caption, how it is performed, style)

pause   seconds of quiet before the line. A negative pause interrupts the line before it.
caption what the viewer reads. "" shows nothing, for sounds such as a gasp.
performed  the same words with acting notes: [gasp] [laugh] [chuckle] [sigh] [cough] [sniff] [groan]
style   "talk", "soft", "shout" or "sing"

A real actor's recording can replace any line: save it as voices/<name>.wav.
"""

WINDOW = [
    ("window_1", 5.4, "", "In Sarn, we light a lantern for everyone we refuse to forget.", None, "soft"),
    ("window_2", 0.9, "", "Some windows hold one. Some hold so many, you could read by them.", None, "soft"),
    ("window_3", 1.3, "", "This one has no name.", None, "soft"),
    ("window_4", 1.2, "", "I have never been able to put it out.", "[sigh] I have never been able to put it out.", "soft"),
]
HOUSE = [
    ("house_1", 0.8, "DARO", "Imri! Get up. The roof is on fire!", "[cough] Imri! Get up. The roof is on fire!", "shout"),
    ("house_2", 0.4, "IMRI", "Only the left side.", "[cough] Only the left side.", "talk"),
    ("house_3", 0.3, "DARO", "Imri, that is the side with the door.", None, "talk"),
    ("house_4", 0.4, "IMRI", "Then stop talking, and help me find it.", None, "talk"),
    ("house_5", 0.1, "DARO", "Leave it! It's only a box. We are leaving, now!", None, "shout"),
    ("house_6", 0.6, "IMRI", "It isn't a box. It's all we have left of them.", "It isn't a box. [sniff] It's all we have left of them.", "soft"),
    ("house_7", 1.1, "IMRI", "One thing. Please. We take one thing.", None, "soft"),
]
FOX = [
    ("fox_1", 0.8, "DARO", "You kept that?", "[sigh] You kept that?", "soft"),
    ("fox_2", 0.5, "IMRI", "You made it for me. The winter Mother died.", None, "soft"),
    ("fox_3", 0.8, "DARO", "It's the best fox I ever carved.", None, "soft"),
    ("fox_4", 0.7, "IMRI", "That's a fox?", "[gasp] That's a fox?", "talk"),
    ("fox_5", 0.4, "IMRI", "All these years, I thought it was a potato.", "All these years, I thought it was a potato. [laugh]", "talk"),
    ("fox_6", 0.1, "DARO", "Give me that.", "[chuckle] Give me that.", "talk"),
]
BEAM = [
    ("beam_1", 0.5, "DARO", "Look out!", None, "shout"),
    ("beam_2", 0.7, "DARO", "Are you hurt? Imri, are you hurt?", "[cough] Are you hurt? Imri, are you hurt?", "shout"),
    ("beam_3", 0.2, "IMRI", "No. No, I'm all right. Go! Go!", "[cough] No. No, I'm all right. Go! Go!", "shout"),
]
RUN = [
    ("run_1", 0.8, "IMRI", "Daro, slow down! I can't breathe!", "[gasp] Daro, slow down! I can't breathe!", "shout"),
    ("run_2", 0.2, "DARO", "Keep hold of my hand. Whatever happens, don't let go.", None, "talk"),
    ("run_3", 0.5, "IMRI", "I can't see the river.", "[cough] I can't see the river.", "talk"),
    ("run_4", 0.3, "DARO", "You don't have to see it. Listen. Walk to the sound.", None, "talk"),
    ("run_5", 0.8, "IMRI", "All I can hear is my heart.", None, "soft"),
    ("run_6", 0.3, "DARO", "Good. That means it's still going.", None, "talk"),
    ("run_7", 1.3, "IMRI", "Daro... where is everyone?", None, "soft"),
    ("run_8", 0.9, "DARO", "Don't look back. Just stay with me.", None, "soft"),
]
SONG = [
    ("song_1", 1.4, "DARO", "One for the river, two for the rain...", None, "sing"),
    ("song_2", 0.4, "IMRI", "No. Not now. I'm seventeen.", "[sigh] No. Not now. I'm seventeen.", "talk"),
    ("song_3", 0.4, "DARO", "You were never too old for it when there was thunder.", None, "talk"),
    ("song_4", 0.1, "IMRI", "That was one time!", None, "talk"),
    ("song_5", 0.8, "DARO", "Three for the road that goes nowhere again...", None, "sing"),
    ("song_6", 0.4, "IMRI", "I hate you.", "[chuckle] I hate you.", "soft"),
    ("song_7", 0.4, "DARO", "I know you do.", None, "soft"),
    ("song_8", 0.9, "DARO", "Four for the light that we leave at the door...", None, "sing"),
    ("song_9", 1.8, "DARO", "Go on. The last line is yours.", None, "soft"),
    ("song_10", 1.8, "IMRI", "And five for the fool who comes back for more.", None, "sing"),
    ("song_11", 0.5, "DARO", "", "[laugh]", "talk"),
    ("song_12", 0.0, "IMRI", "You still sing like a goat.", "[laugh] You still sing like a goat.", "talk"),
]
BRIDGE = [
    ("bridge_1", 1.0, "DARO", "There! The bridge! We're nearly there!", None, "shout"),
    ("bridge_2", 0.3, "IMRI", "It's moving, Daro. It's not going to hold!", None, "shout"),
    ("bridge_3", 0.1, "DARO", "Don't look down. Look at me. Run!", None, "shout"),
]
BRIDGE_FALL = ("bridge_4", 0.12, "IMRI", "Daro!", "Daro!", "shout")       # spoken as the bridge breaks
EDGE = [
    ("edge_1", 0.7, "DARO", "I've got you. I've got you.", "[gasp] I've got you. I've got you.", "shout"),
    ("edge_2", 0.3, "IMRI", "Don't let go. Please, don't let go.", "[gasp] Don't let go. Please, don't let go.", "shout"),
    ("edge_3", 0.2, "DARO", "Look at me. Not down. Look at me.", None, "talk"),
    ("edge_4", 0.7, "IMRI", "I'm scared.", "[sniff] I'm scared.", "soft"),
    ("edge_5", 0.5, "DARO", "I know. I know you are. Give me your other hand.", None, "talk"),
    ("edge_6", 0.6, "IMRI", "I can't reach. I can't reach you.", "[groan] I can't reach. I can't reach you.", "talk"),
    ("edge_7", 0.4, "DARO", "Then I'll hold on. I'll hold on all night, if I have to.", "Then I'll hold on. [sniff] I'll hold on all night, if I have to.", "talk"),
    ("edge_8", 1.1, "DARO", "I won't let go.", None, "soft"),
]
HANDS = [
    ("hands_1", 1.3, "IMRI", "I know.", "[sniff] I know.", "soft"),
    ("hands_2", 1.2, "DARO", "No. No, no. Imri, hold on. Hold on!", None, "shout"),
]
FALL = [("fall_1", 1.5, "DARO", "Imri!", "Imri!", "shout")]

ALL = WINDOW + HOUSE + FOX + BEAM + RUN + SONG + BRIDGE + [BRIDGE_FALL] + EDGE + HANDS + FALL

# Kokoro speaks one passage for each person. Chatterbox then copies that voice for the acted lines.
CAST = {
    "": ("bf_emma", 1.0, "I remember the winters best. The river would go quiet, and the whole valley seemed to hold its breath. "
                         "We would sit by the window, my hands around a warm cup, and wait for the snow to stop."),
    "DARO": ("am_michael", 1.0, "I never wanted any of this. I wanted a small house, a good roof, and my brother asleep by the fire. "
                                "But you do not get to choose the night that changes you. You only get to choose what you hold on to."),
    "IMRI": ("am_puck", 1.05, "You always say that, and then you do it anyway! Remember the time we took the boat? "
                              "You said it was safe, and we were both in the river before breakfast. I still have the scar on my knee."),
}
