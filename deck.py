import numpy as np
import soundfile as sf

class Deck:
    def __init__(self):
        self.audio_buffer= None
        self.sample_rate= None
        self.position= 0
        self.is_playing= False
        self.volume= 1.0

        #looping
        self.loop_enabled= False
        self.loop_start= 0
        self.loop_end= 0
    
    def load(self, file_path):
        #always_2d= True ensures that the audio data is returned as a 2D array, even if it's single channel/
        #This way, we can handle both mono and stereo audio files uniformly.
        data, sample_rate= sf.read(file_path, always_2d= True)
        #enhance peformance by converting to float32
        self.audio_buffer= data.astype(np.float32)
        self.sample_rate= sample_rate
        self.position= 0

    def play(self):
        self.is_playing= True

    def pause(self):
        self.is_playing= False 
    
    def cue(self):
        #reset position to start
        if self.audio_buffer is None:
            return 
        self.position=0

    def seek(self, seconds):
        #jump to specific time in seconds
        if self.audio_buffer is None:
            return
        #convert seconds into sample index
        new_position= int(seconds * self.sample_rate)
        #clamp to valid range
        max_position= len(self.audio_buffer)
        if new_position<0:
            new_position=0
        elif new_position >max_position:
            new_position= max_position
        self.position= new_position

    def set_loop(self, start_sec, end_sec):
        #set loop points in seconds
        if self.audio_buffer is None:
            return
        start_sample= int(start_sec* self.sample_rate)
        end_sample= int(end_sec* self.sample_rate)
        max_length= len(self.audio_buffer)
        # Clamp safely
        start_sample = max(0, min(start_sample, max_length))
        end_sample = max(0, min(end_sample, max_length))

        if start_sample >= end_sample:
            return  # invalid loop

        self.loop_start = start_sample
        self.loop_end = end_sample

    def enable_loop(self):
        self.loop_enabled= True

    def disable_loop(self):
        self.loop_enabled= False

    def get_chunks(self, frames):
        #if not playing or nothing loading return silence
        if not self.is_playing or self.audio_buffer is None:
            return np.zeros((frames, 2), dtype=np.float32)
        #LOOP HANDLING
        if self.loop_enabled:
            #if position is past loop end, wrap around to loop start
            if self.position >= self.loop_end:
                self.position= self.loop_start
            end_position= self.position + frames
            #case1 chunk fully inside loop 
            if end_position <= self.loop_end:
                chunk= self.audio_buffer[self.position:end_position]
                self.position= end_position
            #case2 chunk goes past loop end
            else:
                first_part= self.audio_buffer[self.position: self.loop_end]
                remaining_frames= frames- len(first_part)
                second_part= self.audio_buffer[self.loop_start: self.loop_start+ remaining_frames]

                chunk= np.vstack((first_part, second_part))
                self.position= self.loop_start+ remaining_frames

        else:
    
            end_position= self.position + frames
            chunk= self.audio_buffer[self.position:end_position]

            #if chunk is smaller than requested frame we just end the song
            if len(chunk)< frames:
                padding= np.zeros((frames- len(chunk), 2), dtype=np.float32)
                chunk= np.vstack((chunk, padding))
                self.is_playing= False #stops the song at end

            self.position= end_position
        return chunk* self.volume