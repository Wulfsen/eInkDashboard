import os

import pandas as pd
import random
from canvas import canvas

class Jokes:
    def __init__(self, width: int, height: int, canvasConfig: dict, jokesConfig: dict) -> None:
        self.filePath = os.getcwd()+"/mod_jokes/"+jokesConfig["fileName"]
        self.df_jokes = pd.read_csv(self.filePath)
        self.rdIdx = -1
        self.maxIdx = len(self.df_jokes.index)-1
        self.canvas = canvas.Canvas(width, height, canvasConfig, margins=10, bgcolor="white")
        self.replaceStrDict = jokesConfig.get("replaceStrDict", {})

    def update_RdIdx(self) -> None:
        self.rdIdx = random.randint(0, self.maxIdx)

    def get_random_joke(self) -> str:
        return self.df_jokes.sample(n=1).iloc[0]['Joke']
    
    def get_joke(self, idx: int) -> str:
        if 0 <= idx <= self.maxIdx:
            return self.df_jokes.iloc[idx]['Joke']
        else:
            return "Index out of range"
    
    def increase_counter(self, idx: int) -> None:
        if 0 <= idx <= self.maxIdx:
            self.df_jokes.at[idx, 'Counter'] += 1
    
    def get_counter(self, idx: int) -> int:
        if 0 <= idx <= self.maxIdx:
            return self.df_jokes.at[idx, 'Counter']
        else:
            return -1
        
    def update_jokeFile(self) -> None:
        self.df_jokes.to_csv(self.filePath, index=False)
    
    def write_random_joke_on_canvas(self) -> None:
        self.update_RdIdx()
        self.write_joke_on_canvas(self.rdIdx)
        self.increase_counter(self.rdIdx)
        self.update_jokeFile()
    
    def write_joke_on_canvas(self, idx: int) -> None:
        joke = self.get_joke(idx)

        position = self.canvas.width/2, self.canvas.height/2
        width = self.canvas.width - 2 * self.canvas.margins
        self.canvas.addMultilineText(txt=joke, ft="subheader", fillColor="black", position=position, width=width, replaceStr=self.replaceStrDict, anc="mm")