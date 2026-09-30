#!/usr/bin/env python3
"""synth_sfx.py [outdir]  (default audio/synth)

Original sound effects made from nothing but oscillators, noise and envelopes (ffmpeg lavfi), so they are ours
outright: no library, no licence, no generation. Their vocabulary comes from the reference-post analysis
(renders/av/, A054): clicks on micro-steps, a pop on a UI state change, air on moves, a sub thump on the payoff,
a riser into it. The posts' own audio is NOT used (it belongs to its creators).
Each file is 48 kHz stereo WAV, peak-normalised to about -1 dBFS, with its hit on sample 0 (risers: hit at the end).
"""
import os, subprocess, sys

out = sys.argv[1] if len(sys.argv) > 1 else os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "audio", "synth")
os.makedirs(out, exist_ok=True)
SR = 48000

def make(name, graph, dur):
    p = os.path.join(out, name + ".wav")
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "lavfi", "-i", graph, "-t", f"{dur}", "-ar", str(SR), "-ac", "2",
                    "-af", "loudnorm=I=-16:TP=-1:LRA=7:linear=true,aformat=sample_rates=48000", p], check=True)
    print(p)

# tick: a 2.4 kHz sine burst with a 12 ms exponential decay (a soft, pitched "tik", not a click)
make("tick", f"aevalsrc='0.9*sin(2*PI*2400*t)*exp(-t/0.012)+0.25*sin(2*PI*4800*t)*exp(-t/0.006)':s={SR}:d=0.12", 0.12)
# pop: a UI state change; pitch falls 900 -> 520 Hz over 60 ms, 70 ms decay
make("pop", f"aevalsrc='0.9*sin(2*PI*(520*t+380*0.06*(1-exp(-t/0.06))))*exp(-t/0.07)':s={SR}:d=0.35", 0.35)
# whoosh: pink noise through a band that sweeps up then down (two passes of bandpass), swell in and out over 0.7 s
make("whoosh", f"anoisesrc=color=pink:r={SR}:d=0.8:a=0.9,bandpass=f=900:w=1.6:t=o,highpass=f=180,lowpass=f=5200,"
     f"volume='sin(PI*min(t/0.7,1))^2.2':eval=frame", 0.8)
# whoosh_down: darker, falling air for drops and pull-backs
make("whoosh_down", f"anoisesrc=color=brown:r={SR}:d=0.9:a=0.9,lowpass=f=1400,highpass=f=90,"
     f"volume='sin(PI*min(t/0.85,1))^1.6':eval=frame", 0.9)
# sub: the payoff thump; 70 -> 42 Hz pitch drop, 0.45 s decay, a touch of 2nd harmonic so it reads on phones
make("sub", f"aevalsrc='(0.9*sin(2*PI*(42*t+28*0.08*(1-exp(-t/0.08))))+0.18*sin(4*PI*(42*t+28*0.08*(1-exp(-t/0.08)))))*exp(-t/0.45)*min(t/0.004,1)':s={SR}:d=1.4", 1.4)
# riser: 1.2 s build that ENDS on the hit; noise brightening + a sine climbing 220 -> 880 Hz
make("riser", f"aevalsrc='(0.35*sin(2*PI*(220*t+(880-220)*t*t/(2*1.2)))+0.55*(random(0)*2-1)*pow(t/1.2,2))*pow(t/1.2,2.5)':s={SR}:d=1.2,"
     f"highpass=f=200", 1.2)
# chime_soft: a clean two-partial mallet note (for a quieter second answer beat)
make("chime_soft", f"aevalsrc='(0.8*sin(2*PI*1318.5*t)+0.35*sin(2*PI*2637*t)*exp(-t/0.15))*exp(-t/0.6)*min(t/0.002,1)':s={SR}:d=1.6", 1.6)
# pan_air: the long, gentle pan (A085): pink air through a soft band, swelling to a peak at ~0.9 s and trailing off over 2.4 s
make("pan_air", f"anoisesrc=color=pink:r={SR}:d=2.5:a=0.9,bandpass=f=700:w=1.4:t=o,highpass=f=150,lowpass=f=4200,"
     f"volume='pow(sin(PI*pow(min(t/2.4,1),0.7)),2)':eval=frame", 2.5)
# shimmer: a quiet glassy chord (A5, C#7-ish, E7) with a slow swell and a light 5 Hz shimmer, under the colour change
make("shimmer", f"aevalsrc='(0.5*sin(2*PI*1760*t)+0.35*sin(2*PI*2217.5*t)+0.25*sin(2*PI*2637*t))*pow(sin(PI*min(t/1.6,1)),2)*(0.8+0.2*sin(2*PI*5*t))':s={SR}:d=1.6", 1.6)
# ---- send-button candidates (Alex, 2026-09-30: "look for another send sfx, I don't like the one used"); hit on sample 0
# send_thock: a soft, deep press, 150 Hz body falling from 240 Hz in 25 ms plus a 2.5 ms click of air (a phone "return")
make("send_thock", f"aevalsrc='(0.85*sin(2*PI*(150*t+90*0.025*(1-exp(-t/0.025))))*exp(-t/0.055)+0.35*(random(0)*2-1)*exp(-t/0.0025))*min(t/0.0015,1)':s={SR}:d=0.3", 0.3)
# send_glass: a short, bright glass tick, G6 with two fast-dying partials
make("send_glass", f"aevalsrc='(0.7*sin(2*PI*1568*t)+0.4*sin(2*PI*3136*t)*exp(-t/0.03)+0.2*sin(2*PI*4704*t)*exp(-t/0.015))*exp(-t/0.09)*min(t/0.001,1)':s={SR}:d=0.5", 0.5)
# send_whoop: a pop whose pitch rises 380 -> 900 Hz (40 ms time constant): "sent", going up and out
make("send_whoop", f"aevalsrc='0.9*sin(2*PI*(900*t-520*0.04*(1-exp(-t/0.04))))*exp(-t/0.07)*min(t/0.002,1)':s={SR}:d=0.35", 0.35)
# send_click: press + release, the release 120 ms later, lighter and higher (matches the button springing back)
make("send_click", f"aevalsrc='(0.8*sin(2*PI*1100*t)*exp(-t/0.008)+0.3*(random(0)*2-1)*exp(-t/0.002))*min(t/0.0008,1)+if(gte(t,0.12),0.5*sin(2*PI*1700*(t-0.12))*exp(-(t-0.12)/0.006)+0.2*(random(0)*2-1)*exp(-(t-0.12)/0.0015),0)':s={SR}:d=0.25", 0.25)
# rise: the phone lifting into frame at the film's start (Alex, 2026-09-30). Its loudness IS the phone's speed: the rise in
# s1s2.html is 260 * (1 - spring(t, 1.9 Hz, zeta 0.8)), whose speed is exp(-9.550 t) * sin(7.163 t): peak at 0.090 s, at
# rest by 0.439 s (normalised by 0.2544; ^0.7 widens the body; max(0, .) because sin dips below 0 a hair before 0.439 s and
# pow(negative, 0.7) = NaN, which poisoned the filters into a constant -5 dBFS offset for the rest of the file). Filtered air plus a low tone gliding 80 -> ~110 Hz (lift).
# Retimed 2026-09-30 (Alex: "slow down the phone rise and stretch the sfx"): the rise spring is now 1.0 Hz, speed
# exp(-5.027 t) * sin(3.770 t), peak at 0.171 s, at rest by 0.833 s (same 0.2544 norm: it is scale-free); tone 80 -> ~110 Hz.
make("rise", f"aevalsrc='(0.6*(random(0)*2-1)+0.5*sin(2*PI*(80*t+18*t*t)))*pow(max(0,exp(-5.027*t)*sin(3.770*t)*lt(t,0.833))/0.2544,0.7)':s={SR}:d=1.3,"
     f"highpass=f=50,lowpass=f=2600,aecho=0.7:0.4:45|90:0.22|0.12", 1.3)
