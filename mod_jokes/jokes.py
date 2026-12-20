import os
import unicodedata

import pandas as pd
import random
from canvas import canvas


def normalize_dashes(text: str) -> str:
    if not isinstance(text, str):
        return text

    normalized = []
    for char in text:
        if char == "\u00ad":
            continue
        if unicodedata.category(char) == "Pd" or char == "\u2212":
            normalized.append("\u2014")
        else:
            normalized.append(char)
    return "".join(normalized)


class Jokes:
    def __init__(self, width: int, height: int, canvasConfig: dict, jokesConfig: dict) -> None:
        self.filePath = os.getcwd()+"/mod_jokes/"+jokesConfig["fileName"]
        self.df_jokes = pd.read_csv(self.filePath)
        self.df_jokes["Joke"] = self.df_jokes["Joke"].map(normalize_dashes)
        self.rdIdx = -1
        self.maxIdx = len(self.df_jokes.index)-1
        self.canvas = canvas.Canvas(width, height, canvasConfig, margins=10, bgcolor="white")
        replace_str_dict = jokesConfig.get("replaceStrDict", {})
        self.replaceStrDict = {
            normalize_dashes(key): value
            for key, value in replace_str_dict.items()
        }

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