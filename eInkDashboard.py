import os
import json
import locale
import time
from datetime import datetime

from waveshare_lib import epd7in5b_V2

from mod_jokes import jokes
from mod_weather import weather
from mod_financeChart import financeChart
from mod_trashCalendar import trashCalendar
from canvas import canvas

EDP_WIDTH: int = 800
EDP_HEIGHT: int = 480

#Load config data
with open(os.getcwd() + '/config.json') as config_file:
    configData = json.load(config_file)

weatherConfig = configData['weather']
canvasConfig = configData['canvas']
financeBtcConfig = configData['financeBTC']
financeEthConfig = configData['financeETH']
trashConfig = configData['trash']
jokesConfig = configData['jokes']

def updateWeatherWidget(w_wdg: weather.Weather) -> None:
    w_wdg.canvas.eraseCanvas()
    w_wdg.fetch_weather_actual()
    w_wdg.fetch_weather_forecast()
    w_wdg.convert_forecast_to_dataframe()
    w_wdg.summarize_weather_forecast()
    w_wdg.print_weather_forecast(6) #6 days forecast

def updateFinanceWidget(f_wdg: financeChart.FinanceChart) -> None:
    f_wdg.canvas.eraseCanvas()
    f_wdg.fetch_finance_data()
    f_wdg.plot_candle_chart()

def updateTrashWidget(t_wdg: trashCalendar.TrashCalendar) -> None:
    t_wdg.canvas.eraseCanvas()
    t_wdg.printTrashCalendar()

def is_in_hour_window(hour: int, currentHr: int, intervalHrs: float) -> bool:
    distance = (hour - currentHr) % 24
    if distance > 12:
        distance = 24 - distance
    return distance <= intervalHrs / 2

def updateJokesWidget(j_wdg: jokes.Jokes, newJokesAt: list, updateIntervalHrs: int) -> None:
    currentHr = datetime.now().hour

    for hour in newJokesAt:
        if is_in_hour_window(hour, currentHr, updateIntervalHrs):
            j_wdg.canvas.eraseCanvas()
            j_wdg.write_random_joke_on_canvas()
            return
    #j_wdg.canvas.eraseCanvas()
    #j_wdg.write_random_joke_on_canvas()

def main()->None:

    try:
        locale.setlocale(locale.LC_TIME, 'de_DE.UTF-8')
    except:
        print("Locale konnte nicht gesetzt werden. Wochentage werden möglicherweise nicht korrekt angezeigt.")
    
    os.environ["TZ"] = "Europe/Berlin"
    time.tzset()
    
    epd = epd7in5b_V2.EPD()
    
    db_black = canvas.Canvas(EDP_WIDTH, EDP_HEIGHT, canvasConfig, margins=10, bgcolor="white")
    db_red = canvas.Canvas(EDP_WIDTH, EDP_HEIGHT, canvasConfig, margins=10, bgcolor="white")

    # init widgets
    w_width = EDP_WIDTH
    w_height = int(EDP_HEIGHT*0.4)
    w = weather.Weather(w_width, w_height, canvasConfig, weatherConfig)

    f1_width = int(EDP_WIDTH / 2)
    f1_height = int(EDP_HEIGHT*0.4)
    f1 = financeChart.FinanceChart(f1_width, f1_height, canvasConfig, financeBtcConfig)

    f2_width = int(EDP_WIDTH / 2)
    f2_height = int(EDP_HEIGHT*0.4)
    f2 = financeChart.FinanceChart(f2_width, f2_height, canvasConfig, financeEthConfig)

    t_width = int(EDP_WIDTH * 0.5)
    t_height = int(EDP_HEIGHT*0.2)
    t = trashCalendar.TrashCalendar(t_width, t_height, canvasConfig, trashConfig)
    t_red = trashCalendar.TrashCalendar(t_width, t_height, canvasConfig, trashConfig, isRed=True)

    j_width = int(EDP_WIDTH * 0.5)
    j_height = int(EDP_HEIGHT*0.2)
    j = jokes.Jokes(j_width, j_height, canvasConfig, jokesConfig)


    while True:
        db_black.eraseCanvas()
        db_red.eraseCanvas()

        updateWeatherWidget(w)
        updateFinanceWidget(f1)
        updateFinanceWidget(f2)
        updateTrashWidget(t)
        updateTrashWidget(t_red)
        updateJokesWidget(j, jokesConfig["newJokesAt"], canvasConfig["update_interval_hrs"])

        db_black.addImage(w.canvas.img, (0,0))
        
        db_black.addImage(f2.canvas.img, (f1_width,w_height))
        db_black.addImage(f1.canvas.img, (0,w_height))
        
        db_black.addImage(t.canvas.img, (0,w_height+f1_height))
        db_red.addImage(t_red.canvas.img, (0,w_height+f1_height))

        db_black.addImage(j.canvas.img, (f1_width,w_height+f1_height))
        
        db_black.draw.line([(0,w_height),(EDP_WIDTH,w_height)], fill="black", width=1)    
        db_black.draw.line([(f1_width,w_height),(f1_width,w_height+f1_height)], fill="black", width=1)
        db_black.draw.line([(0,w_height+f1_height),(EDP_WIDTH,w_height+f1_height)], fill="black", width=1)
        db_black.draw.line([(t_width,w_height+f1_height),(t_width,EDP_HEIGHT)], fill="black", width=1)
        #db_black.saveImage("black.bmp")
        #db_red.saveImage("red.bmp")

        epd.init()
        epd.display(epd.getbuffer(db_black.img), epd.getbuffer(db_red.img))
        time.sleep(5)

        epd.sleep()

        time.sleep(canvasConfig["update_interval_hrs"] * 60 * 60) #update every 2 hours

if __name__ == '__main__':
    main()