# Lab 4: Make Some Sounds

The robot has a small speaker built into its board. In this lab, we play
single notes, string them into a chime, and give each robot action its
own sound, so you can hear what the robot is doing without even looking.

!!! mascot-welcome "Welcome back, maker!"
    ![Sparky waving](../../img/mascot/welcome.png){ class="mascot-admonition-img" }
    Every time I power up, I play a happy little chime. Today, you'll
    write that chime yourself, and then invent some new sounds for me!

## What You Need

- Your robot, plugged into your computer

## What You'll Learn

- How **frequency** sets the pitch of a sound
- How to write a function that plays a note
- How sounds can tell you what a robot is doing

## Step 1: Play One Note

A sound is air shaking back and forth. How many times it shakes each
second is its **frequency**, measured in hertz (Hz). A high frequency
sounds high, and a low frequency sounds low. We make the speaker shake
with PWM, the same tool that powers the motors:

```python
from machine import Pin, PWM
from utime import sleep
import config

speaker = PWM(Pin(config.SPEAKER_PIN))
speaker.freq(440)           # the note A: 440 shakes per second
speaker.duty_u16(1000)      # sound on, quietly
sleep(0.5)
speaker.duty_u16(0)         # sound off
```

You should hear a beep for half a second. `freq()` picks the pitch, and
`duty_u16()` turns the sound on and off. A bigger duty number is louder.

!!! mascot-warning "Can't hear anything?"
    ![Sparky warning](../../img/mascot/warning.png){ class="mascot-admonition-img" }
    My board has a tiny **mute switch** for the speaker. If it's flipped
    to mute, I stay silent no matter what your code says. Check it
    before you hunt for a bug that isn't there!

## Step 2: A Function for Notes

Playing a note takes four lines. Instead of copying them every time, we
put them in a function. Then a chime is just a loop over three numbers:

```python
from machine import Pin, PWM
from utime import sleep
import config

speaker = PWM(Pin(config.SPEAKER_PIN))

def play_note(frequency, seconds):
    speaker.freq(frequency)
    speaker.duty_u16(1000)
    sleep(seconds)
    speaker.duty_u16(0)

for frequency in (523, 659, 784):   # the notes C, E, and G, going up
    play_note(frequency, 0.15)
```

This is the robot's "ready" chime. Notes going up sound happy and
hopeful. Try `(784, 659, 523)` to hear them going down instead.

## Step 3: A Sound for Every Action

Now let's give each thing the robot does its own sound. Each sound is a
small function, so the robot's main program can call `sound_go()` or
`sound_turn()` without caring how the sound is made:

```python
from machine import Pin, PWM
from utime import sleep
import config

speaker = PWM(Pin(config.SPEAKER_PIN))

def play_note(frequency, seconds):
    speaker.freq(frequency)
    speaker.duty_u16(1000)
    sleep(seconds)
    speaker.duty_u16(0)

def sound_go():         # a quick chirp up: "let's go!"
    play_note(784, 0.05)
    play_note(1047, 0.05)

def sound_turn():       # one short beep
    play_note(500, 0.1)

def sound_error():      # a low buzz: "something is wrong"
    play_note(150, 0.3)

for sound in (sound_go, sound_turn, sound_error):
    sound()
    sleep(1)
```

Listen to all three. Each one should be easy to tell apart, even from
across the room.

!!! mascot-thinking "Why low for errors?"
    ![Sparky thinking](../../img/mascot/thinking.png){ class="mascot-admonition-img" }
    Lots of machines use low, buzzy sounds for problems and high, quick
    sounds for good news. Think of a game show buzzer versus a "ding!"
    Your brain learns these patterns, so a good sound tells you what
    happened before you even look.

## Try It Yourself

- Invent a sound for "backing up". Many trucks beep slowly when they back
  up. Can you copy that?
- Play the first line of a song you know. Search online for "note
  frequencies" to find the numbers for each note.
- Change `1000` to `5000` in `play_note()`. What happens to the volume?

## What's Happening Under the Hood

The speaker is a **piezo** speaker. Inside is a thin disk that bends a
tiny bit every time the pin turns on. With PWM at 440 Hz, the disk bends
back and forth 440 times a second. That shaking pushes the air, and the
air carries the sound to your ears.

`duty_u16(0)` stops the pin from switching, so the disk stops moving and
the sound ends.

## Check Your Understanding

1. What does a higher frequency sound like?
2. Why do we put the four lines for a note into a function?
3. You hear no sound, but the program runs with no errors. What is the
   first thing to check?

## Full Code

The robot's sounds live in its main program,
[`main.py`](https://github.com/dmccreary/stem-robots/blob/main/src/kits/thinking-spot-bot/main.py):
look for `play_ready()`, `play_go()`, and `play_error()`.

!!! mascot-celebration "Now I can talk!"
    ![Sparky celebrating](../../img/mascot/celebration.png){ class="mascot-admonition-img" }
    You turned numbers into music and gave each robot action its own
    voice. Next, let's give me eyes, with a laser!
