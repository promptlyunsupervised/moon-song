from math import cos, tau
from threading import Thread
from datetime import date as day
from sys import argv  # for any night
MONTH = 29.530588853  # days in one moon
FIRST = day(2000, 1, 6).toordinal()  # known
SHAPES = "new crescent half gibbous full".split()


class Moon:  # unseen
    age = passed = strides = 0  # nothing is counted
    sides, water = ([], []), []  # two open hands
    seen, cells, calendar = [], [], []  # and


def tonight():  # only an evening, and somebody asking
    asked = argv[1:] or [str(day.today())]  # or now
    night = day.fromisoformat(asked[0])  # the date
    return night.toordinal() - FIRST  # days back


def walk(moons):  # and a long road of moons past
    span = moons * MONTH  # one great stride
    while Moon.age >= span:  # is there more road
        Moon.age -= span  # then let the years go by
        Moon.passed += moons  # and wave to every moon
        if Moon.strides % 2:  # is it the left foot now?
            Moon.strides += 1  # left foot, over the hills,
            print(Moon.passed, end=" ")  # and count out
        else:
            Moon.strides += 1  # right foot, after it,
            print(Moon.passed, end=" ")  # softly
    assert Moon.age < span  # no more road here


def light():  # somewhere behind us, the sun.
    turn = Moon.age / MONTH * tau  # go round
    edge = cos(turn)  # where a shadow is resting
    near = 1 - max(0, edge)  # the side that is lit
    far = max(0, -edge)  # the side that waits a while
    if Moon.age < MONTH / 2:  # is it growing, the light?
        side = far, near  # then climb up with it, and climb
        return *side, 1  # up past the roofs and up past words,
    return near, far, -1  # go down, so easy


def rim():  # the thin edge where every moon begins
    n = round(4 * Moon.face[0])  # what light now
    half = ("@" * n).rjust(4, ".")  # a little of it
    if n > 2:  # if there is a little light on the edge,
        Moon.seen.append(n)  # then it is real enough,
        half = half.replace("@@@", "@o@", 1)  # old scar
    else:
        Moon.seen.append(n)  # dark but here
        half = half.replace("@", "o", 1)  # faint
    Moon.cells.append(4)  # four small windows left open late
    Moon.sides[0].append(half[::Moon.face[2]])  # thinly


def brow():  # the slow curve above it, opening
    n = round(6 * Moon.face[0])  # what light is up there
    half = ("@" * n).rjust(6, ".")  # laid out in a line
    if n > 3:  # if there is more of it awake, by now,
        Moon.seen.append(n)  # then it too has been seen
        half = half.replace("@@@", "@o@", 1)  # old scars
    else:
        Moon.seen.append(n)  # still there
        half = half.replace("@", "o", 1)  # fading
    Moon.cells.append(6)  # six windows, and all are lit
    Moon.sides[0].append(half[::Moon.face[2]])  # wide


def seas():  # the old dry seas of it, all
    n = round(7 * Moon.face[0])  # what light on water
    half = ("@" * n).rjust(7, ".")  # though no water ran
    if n > 3:  # if there is more of it lit than not, sing it
        Moon.seen.append(n)  # we have seen it, we have seen it
        half = half.replace("@@@@", "@oo@", 1)  # a quiet sea
    else:
        Moon.seen.append(n)  # dark sea
        half = half.replace("@", "o", 1)  # shoals
    Moon.cells.append(7)  # seven windows and some music,
    Moon.sides[0].append(half[::Moon.face[2]])  # tide


def heart():  # the middle, the widest of it
    n = round(8 * Moon.face[0])  # how much light can it be
    half = ("@" * n).rjust(8, ".")  # as much as can be,
    if n > 4:  # if there is more light in it than dark, sing it
        Moon.seen.append(n)  # everybody, we saw it, we saw it,
        half = half.replace("@@@@", "@oo@", 1)  # the storm sea,
    else:
        Moon.seen.append(n)  # dark, so wide
        half = half.replace("@", "o", 1)  # still
    Moon.cells.append(8)  # eight windows and the whole night
    Moon.sides[0].append(half[::Moon.face[2]])  # wide open


def west():  # the left hand of the moon, when it is
    rim()  # so it comes, a bit of light
    brow()  # then there is more of that
    seas()  # and seas, that never were
    heart()  # and the heart of it, all
    heart()  # the heart of it, again
    seas()  # the seas, going out now
    brow()  # a little less of that,
    rim()  # so it goes, a line of it


def east():  # and the right hand, if there is light to it,
    for w in 4, 6, 7, 8, 8, 7, 6, 4:  # on
        count = round(w * Moon.face[1])
        dim = "." * (w - count)  # so dark
        lit = "@" * count  # and then bright
        half = dim + lit  # side by side, like that
        half = half[::Moon.face[2]]  # turns
        if count > w / 2:  # mostly light?
            Moon.seen.append(count)  # yes, so much
            half = half.replace("@@@@", "@@o@", 1)  # oh
        else:
            Moon.seen.append(count)  # still
            half = half.replace("@", "o", 1)  # oh,
        Moon.cells.append(w)  # more windows
        Moon.sides[1].append(half)  # and lay it by
        rows = len(Moon.sides[1])  # count
    assert rows == len(Moon.cells) / 2  # we met
    return rows  # and the two halves are one whole


def shade(w, side):  # the same moon with the light gone,
    n = round(w * Moon.face[side])  # left
    half = ("@" * n).rjust(w, ".")  # nobody sings,
    half = half[::Moon.face[2]]  # turn slow
    Moon.seen.append(n)  # hardly anything to speak
    Moon.cells.append(w)  # but it is here
    Moon.sides[side].append(half)  # waiting


def dusk():  # the left hand, when it is all dark
    shade(4, 0)  # who is there,
    shade(6, 0)  # only the moon,
    shade(7, 0)  # with her back,
    shade(8, 0)  # facing us all
    shade(8, 0)  # and her face,
    shade(7, 0)  # to the sun,
    shade(6, 0)  # never gone,
    shade(4, 0)  # only away


def hush():  # and the right hand comes after
    share = Moon.face[1]  # wait for them,
    assert 0 <= share  # let the left go on,
    assert share <= 0.5  # then come after
    shade(4, 1)  # is she here
    shade(6, 1)  # only a moon
    shade(7, 1)  # her back
    shade(8, 1)  # facing us all
    shade(8, 1)  # her face is
    shade(7, 1)  # sunward,
    shade(6, 1)  # never gone,
    shade(4, 1)  # only away now


class On:  # a lake,
    def gleam():  # and if it is bright, a lake too
        for w in 8, 6, 5:  # every wave has one, each wave of it
            ripple = "~" * w  # a piece of it, and a piece of it, so
            ripple = ripple.center(20)  # all of it moves, all of it is
            Moon.water.append(ripple)  # light on light on light on light on
            assert len(ripple) == 20  # light to the left and the right
        deep = len(Moon.water)  # how far down does the light go now
        assert deep == 3  # further than that, further than that
        for w in 4, 2, 1:  # then smaller, and further, going
            ripple = "~" * w  # a piece of it, and a piece of it
            ripple = ripple.center(20)  # all of it moves, all of it,
            Moon.water.append(ripple)  # light on light on light on light
            assert len(ripple) == 20  # light to the left and light to right
        deep = len(Moon.water)  # how far down does the light go, can you
        assert deep == 6  # as far as we can see, and then go further

    def stars():  # and if it is dark, then the stars do
        for x in 4, 14, 8, 17, 11:  # one, and then one, and then one, and so on
            star = " " * x + "*"  # small, and very far away, and very old,
            Moon.water.append(star)  # and their light came all this
        assert Moon.water  # you could not see them if it was bright

    def say(text):  # and at the end of it, tell all of them
        gap = (20 - len(text)) // 2  # make room,
        line = " " * gap + text  # and speak
        if Moon.lit > 0.5:  # or shout, if bright
            line = line.upper()  # sing it out over all the rooftops
            line = line.replace(".", "!")  # and not just the words of it
            print(line)  # as loud as you like, as loud as you dare, sing it,
        else:
            line = line.lower()  # soft, now
            print(line)  # good night


def ahead(k):  # and when you should look up, and what
    quarter = int(Moon.age * 4 / MONTH) + k  # the next turning
    moons = Moon.passed + quarter / 4  # all of them and a quarter
    when = day.fromordinal(FIRST + round(moons * MONTH))  # that day
    if quarter % 2:  # is it one of the half moons, with two faces
        name = "half"  # half of it here and half of it far away yet
        note = "growing" if quarter % 4 == 1 else "fading"  # more
    else:
        name = "full" if quarter % 4 else "new"  # all, or none
        note = "go out and look" if quarter % 4 else "see the stars"
    Moon.calendar.append(f"{when:%b %d}  {name} moon, {note}")  # so


def tell():  # and say what we saw here tonight,
    Moon.lit = sum(Moon.seen) / sum(Moon.cells)  # there
    name = SHAPES[round(Moon.lit * 4)]  # names
    rows = map("{:>10}{}".format, *Moon.sides)  # so
    print("\n", *rows, *Moon.water, sep="\n")  # look, it
    print(f"\n{name} moon, {Moon.lit:.0%} lit\n")  # yes
    print(*Moon.calendar, sep="\n")  # here is when


Moon.age = tonight()  # look
walk(235)  # for 19 years
walk(99)  # for eight
walk(37)  # and three years on
walk(12)  # then a year
walk(3)  # and only a season
walk(1)  # one moon,
Moon.face = light()  # turn
left = Thread(target=[dusk, west][Moon.face[0] > 0.5])  # so
right = Thread(target=[hush, east][Moon.face[1] > 0.5])  # then
glow = Thread(target=[On.stars, On.gleam][sum(Moon.face[:2]) > 1])  # oh
left.start()  # now, both of you, now
right.start()  # and sing it to one another,
ahead(1)  # look up, it's
ahead(2)  # coming up over the
ahead(3)  # rooftops, a
glow.start()  # and now there is more of it,
ahead(4)  # rock
ahead(5)  # its light
ahead(6)  # only to give it
ahead(7)  # for free
ahead(8)  # every evening
left.join()
glow.join()
right.join()  # rest
tell()  # look, it is
print("\n", Moon.passed, "moons, ", Moon.strides, "strides")  # more
if Moon.lit > 0.5:  # yes
    On.say("a bright night.")  # for you and for them
    On.say("go outside.")  # somebody is looking up too,
    On.say("look up.")  # and it is looking down at all of us
else:
    On.say("a dark night.")  # for them,
    On.say("go outside.")  # beside you
    On.say("now let the stars talk.")
