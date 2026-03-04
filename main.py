from deck import Deck
from audio_engine import AudioEngine
import time
deck_a= Deck()
deck_b= Deck()

deck_a.load('song1.wav')
deck_b.load('song2.wav')

deck_a.play()
deck_b.play()

#create engine
engine= AudioEngine(deck_a, deck_b)

engine.crossfader=0.5
engine.master_volume=0.8

engine.start()

print("Playing... Press Ctrl+C to stop.")

try:
    while True:
        time.sleep(1)
except KeyboardInterrupt:
    print('stopping audio engine')
    engine.stop()

