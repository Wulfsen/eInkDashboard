import os

from PIL import Image
from icalendar import Calendar
from datetime import datetime, timezone, timedelta
from canvas import canvas

class TrashCalendar:
    def __init__(self, width: int, height: int, canvasConfig: dict, trashConfig: dict, isRed: bool = False) -> None:
        self.canvas = canvas.Canvas(width, height, canvasConfig, margins=10, bgcolor="white")
        self.trashConfig = trashConfig
        self.iconFolderPath: str = os.getcwd() + "/mod_trashCalendar/icons/"
        self.trashEvents: list = self.importICSfile(os.getcwd() + "/" + trashConfig['calendar'])
        self.nextEventDt : datetime = None #used to set icon
        self.nextEventText : str = None #used to set icon
        self.isRed : bool = isRed

    def setIcon(self, color: str) -> None:
        filename = self.identifyIcon(self.nextEventText)
        #print(f"Identified icon for next event '{self.nextEventText}': {filename}")
        icon = Image.open(self.iconFolderPath + filename)#.convert("RGBA")
        size = self.canvas.width if self.canvas.width < self.canvas.height else self.canvas.height
        size = size - self.canvas.margins * 2

        icon = icon.resize((size, size), resample=Image.Resampling.LANCZOS)
        x = self.canvas.width - size - self.canvas.margins
        y = self.canvas.margins
        self.canvas.img.paste(icon, (x, y), icon)

    def importICSfile(self, filePath: str) -> list:
        with open(filePath, 'r') as f:
            calendar = Calendar.from_ical(f.read())
        
        events = []

        for component in calendar.walk():
            if component.name == "VEVENT":
                dtstart = component.get('dtstart').dt
                
                #check if dtstart is a date object, if so convert it to datetime object with time set to 00:00 and timezone set to UTC
                if not isinstance(dtstart, datetime):
                    dtstart = datetime.combine(dtstart, datetime.min.time()).replace(tzinfo=timezone.utc)

                #check if dtstart has timezone info, if not set it to UTC
                if dtstart.tzinfo is None:
                    dtstart = dtstart.replace(tzinfo=timezone.utc)

                h = self.trashConfig.get('altertTimeHours', 14) #default to 14 if not set
                dtstart = dtstart.replace(hour=h, minute=0, second=0, microsecond=0)
                
                text = component.get('summary')
                idxOpenBracket = text.find("(")
                idxCloseBracket = text.find(")")
                if idxOpenBracket != -1 and idxCloseBracket != -1:
                    text = text[:idxOpenBracket] + text[idxCloseBracket+1:]
                
                events.append((dtstart, text))
        
        events.sort(key=lambda x: x[0]) #sort events by date
        return events

    def identifyIcon(self, text: str) -> str:
        for key in self.trashConfig['identifier']:
            if key in text.lower():
                iconKey = self.trashConfig['identifier'][key]
                return self.trashConfig['iconList'][iconKey]
        
        return self.trashConfig['iconList']['error']
    
    def printTrashCalendar(self) -> None:
        x : int = self.canvas.margins
        y : int = self.canvas.margins
        text : str = ""
        needsHighlight : bool = False
        textColor : str = "black"
        textFont : str = "body"

        text = "Müll"
        if not self.isRed: self.canvas.addText(txt=text, ft="header", fillColor="black", position=(x, y))
        y = y + self.canvas.getStrHeight("header")

        now = datetime.now(timezone.utc)
        counter : int = 0
        updatedNextEvent : bool = False 
        for event in self.trashEvents:
            if counter >= self.trashConfig['eventsToShow']:
                break
            #print events and set nextEvent to first event that is in the future
            if event[0] >= now and counter < self.trashConfig['eventsToShow']:
                textFont = "body"
                needsHighlight = False
                if not updatedNextEvent: #ensures nextEvent is the first event that is in the future, not the last one
                    self.nextEventDt = event[0]
                    self.nextEventText = event[1]
                    
                    needsHighlight = self.nextEventDt < now + timedelta(hours=24)
                    if self.isRed and needsHighlight:
                        self.setIcon("red")
                    elif not self.isRed and not needsHighlight:
                        self.setIcon("black")
                    
                    updatedNextEvent = True

                text = f"{event[0].strftime('%a %d.%m.%Y')} - {event[1]}"

                if self.isRed and needsHighlight:
                    textColor = "red"
                    textFont = "body_bold"
                elif self.isRed and not needsHighlight:
                    textColor = "white" #invisible text, will not be printed
                elif not self.isRed and needsHighlight:
                    textColor = "white" #invisible text, will not be printed
                else:
                    textColor = "black"

                self.canvas.addText(txt=text, ft=textFont, fillColor=textColor, position=(x, y))
                
                y = y + self.canvas.getStrHeight(textFont)
                
                counter += 1