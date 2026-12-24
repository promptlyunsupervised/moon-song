# A program that is also a song

`moon.py` works out the phase of the moon for any night, draws it, and lists the
next eight half, full and new moons. It is also a piece of music. The length of
each line is a note, loops are repeats, waiting is harmony, and threads are voices.
The comments are the lyrics. Because the program takes different paths on
different nights, the song changes with the moon.

- `index.html` is the page: watch and listen, or choose a text file of your own.
- `moon.py` is the song. It needs only Python: `python moon.py 2027-01-07`
- `listen.py` turns a running Python program into sound. It needs numpy.

## Safety

The web page never runs a visitor's file and never sends it anywhere. It measures
the lines inside the visitor's browser, and the page's Content Security Policy
blocks all outgoing connections and all outside scripts.

`listen.py` is different: it really does run the program you give it. Only use it
on programs you trust.

The moon dates are averages, usually right to within a day.

## Credits

Idea by Promptly Unsupervised. Code and music by Claude (Opus 5.6, high thinking).
