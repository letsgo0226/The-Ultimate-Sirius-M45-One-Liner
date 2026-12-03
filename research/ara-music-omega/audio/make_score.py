import json
from pathlib import Path

# Eight one-bar vocal lines inside a twelve-bar arrangement (116 BPM).
# A syllable is [MIDI pitch, onset consonant, nucleus, coda consonant].
vocal = {
    2: [("Small",69,"sm","AW","l"),("lights",71,"l","AI","ts"),("rise",74,"r","AI","z"),("slow",73,"sl","OU","")],
    3: [("Through",71,"th","OO",""),("the",69,"dh","UH",""),("glass",66,"gl","AE","s"),("now",64,"n","AU","")],
    4: [("Bright",66,"br","AI","t"),("threads",69,"thr","EH","dz"),("cross",71,"kr","AW","s"),("time",73,"t","AI","m")],
    5: [("Leave",74,"l","EE","v"),("a",73,"","UH",""),("door",69,"d","AW","r"),("wide",66,"w","AI","d")],
    7: [("Keep",69,"k","EE","p"),("one",71,"w","UH","n"),("note",73,"n","OU","t"),("warm",76,"w","AW","rm")],
    8: [("Sing",78,"s","IH","ng"),("it",76,"","IH","t"),("back",74,"b","AE","k"),("home",73,"h","OU","m")],
    9: [("Day",74,"d","EI",""),("breaks",73,"br","EI","ks"),("like",71,"l","AI","k"),("gold",69,"g","OU","ld")],
    10:[("We",71,"w","EE",""),("can",69,"k","AE","n"),("start",66,"st","AH","t"),("new",62,"n","OO","")],
}
chords = [
    ("Bm7",[47,54,57,62]),("Gmaj7",[43,50,54,59]),("Dadd9",[50,57,62,64]),("Aadd9",[45,52,59,61]),
    ("Bm7",[47,54,57,62]),("Gmaj7",[43,50,54,59]),("Em7",[40,47,50,55]),("A7",[45,52,55,61]),
    ("Dadd9",[50,57,62,64]),("A/C#", [49,52,57,61]),("Bm7",[47,54,57,62]),("Dadd9",[50,57,62,64])
]
vo = []
for bar, words in vocal.items():
    for idx, (word, pitch, attack, nucleus, coda) in enumerate(words):
        vo.append(dict(step=8*bar+2*idx,dur_steps=2,pitch=pitch,word=word,onset=attack,vowel=nucleus,coda=coda))
x = {
"L": {"language":"en", "title":"A Door for Dawn","text":[" ".join(w[0] for w in l) for l in vocal.values()]},
"M": {"lead":vo},
"H": {"bars":[dict(chord=n,voicing=p) for n,p in chords]},
"R": {"bpm":116,"beats_per_bar":4,"steps_per_beat":2,"subdivision_swing_parts":[0,2,0,2,0,2,0,2],"subdivision_swing_denominator":100},
"I": {"keys":"additive felt keys and bell","bass":"layered sine / octave","drums":"synthetic kick, filtered noise snare and hats","vocals":"synthetic additive formant voice"},
"V": {"voices":["lead","diatonic-style scored harmony"],"harmony_by_step":{"64":74,"66":69,"68":69,"72":69,"74":69,"78":64,"80":66,"82":66,"84":62,"86":59},"vibrato_cents":24,"vibrato_hz_parts":[51,10],"voice_identity":"none; synthetic only"},
"A": {"intro_bars":[0,1],"instrumental_break_bar":6,"outro_bar":11,"bars":12,"tail_milliseconds":460,"pitch_a4_hz":440},
"X": {"sample_rate":32000,"sample_bits":16,"pan_percent":{"keys":-24,"bass":0,"drums":12,"lead":-6,"harmony":27},"peak_target_milli_fs":820,"master_ceiling":"linear peak normalization for PCM demo","seed":444}
}
Path(__file__).with_name("score.json").write_text(json.dumps(x,sort_keys=True,separators=(",",":"),ensure_ascii=False)+"\n", encoding="utf8")
