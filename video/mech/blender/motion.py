"""Mech walk, shared by the simulation on the monitor and the finished mech."""
from lib import *
from mech import ANK
def foot(p, stride, lift):
    """p 0..1: first 60 % planted (slides back), rest swings forward. Returns y (forward = -), z, pitch"""
    p %= 1
    if p < .6: u = p/.6; return -stride/2+stride*u, ANK, 0
    u = (p-.6)/.4; return stride/2-stride*smooth(u), ANK+lift*math.sin(PI*u), .35*math.sin(PI*u)*(1 if u < .5 else -.4)
def walk(m, f, t, amp=1.):
    st = .62*amp; L = foot(t, st, .26*amp); R = foot(t+.5, st, .26*amp); a = 2*PI*t
    m.pose(f, root=(.05*math.sin(a+.6)*amp, 0, 2.17+.03*math.cos(2*a)), lean=.03, roll=.02*math.sin(a+.6), footL=L, footR=R, torso=(.02, 0, .09*math.sin(a)*amp), head=(0, 0, -.08*math.sin(a)*amp),
           shoL=(.30*math.sin(a)*amp, 0, 0), shoR=(-.30*math.sin(a)*amp, 0, 0), elbL=.5, elbR=.5)
