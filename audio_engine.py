import sounddevice as sd
import numpy as np
class AudioEngine:
    def __init__(self, deck_a, deck_b):
        self.deck_a= deck_a
        self.deck_b= deck_b
        self.sample_rate= 44100
        self.block_size=1024
        self.crossfader= 0.5
        self.master_volume=1.0

        self.stream= sd.OutputStream( 
            self.sample_rate, 
            channels= 2, 
            blocksize=self.block_size, 
            callback= self.audio_callback,
        )
           

    def audio_callback(self, outdata, frames, time, status):
            chunk_a= self.deck_a.get_chunks(frames)
            chunk_b= self.deck_b.get_chunks(frames)
            #crossfade between the two decks
            x= self.crossfader
            gain_a= np.cos(x* np.pi/2)
            gain_b= np.sin(x* np.pi/2)
            mixed= (chunk_a * gain_a) + (chunk_b * gain_b)
            mixed= mixed* self.master_volume 
            mixed= np.clip(mixed, -1.0, 1.0)
            #RMS value
            rms= np.sqrt(np.mean(np.square(mixed))) 
            outdata[:]= mixed

    def start(self):
            self.stream.start()

    def stop(self):
            self.stream.stop()