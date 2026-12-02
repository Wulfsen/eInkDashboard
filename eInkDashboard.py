import os
import json
import locale
import time

from waveshare_lib import epd7in5_V2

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
    w_wdg.fetch_weather_actual()
    w_wdg.fetch_weather_forecast()
    w_wdg.convert_forecast_to_dataframe()
    w_wdg.summarize_weather_forecast()
    w_wdg.print_weather_forecast(6) #6 days forecast

def updateFinanceWidget(f_wdg: financeChart.FinanceChart) -> None:
    f_wdg.fetch_finance_data()
    f_wdg.plot_candle_chart()

def updateTrashWidget(t_wdg: trashCalendar.TrashCalendar) -> None:
    t_wdg.printTrashCalendar()

def updateJokesWidget(j_wdg: jokes.Jokes) -> None:
    j_wdg.write_random_joke_on_canvas()

def main()->None:

    try:
        locale.setlocale(locale.LC_TIME, 'de_DE.UTF-8')
    except:
        print("Locale konnte nicht gesetzt werden. Wochentage werden möglicherweise nicht korrekt angezeigt.")
    
    #epd = epd7in5_V2.EPD()
    #epd.init()
    
    db_black = canvas.Canvas(EDP_WIDTH, EDP_HEIGHT, canvasConfig, margins=10, bgcolor="white")
    db_red = canvas.Canvas(EDP_WIDTH, EDP_HEIGHT, canvasConfig, margins=10, bgcolor="white")

    w_width = EDP_WIDTH
    w_height = int(EDP_HEIGHT*0.4)
    #print(f"Weather Canvas: width={w_width}, height={w_height}")
    w = weather.Weather(w_width, w_height, canvasConfig, weatherConfig)
    updateWeatherWidget(w)

    f1_width = int(EDP_WIDTH / 2)
    f1_height = int(EDP_HEIGHT*0.4)
    #print(f"Finance Chart (BTC) Canvas: width={f1_width}, height={f1_height}")
    f1 = financeChart.FinanceChart(f1_width, f1_height, canvasConfig, financeBtcConfig)
    updateFinanceWidget(f1)

    f2_width = int(EDP_WIDTH / 2)
    f2_height = int(EDP_HEIGHT*0.4)
    #print(f"Finance Chart (ETH) Canvas: width={f2_width}, height={f2_height}")
    f2 = financeChart.FinanceChart(f2_width, f2_height, canvasConfig, financeEthConfig)
    updateFinanceWidget(f2)

    t_width = int(EDP_WIDTH * 0.5)
    t_height = int(EDP_HEIGHT*0.2)
    #print(f"Trash Calendar Canvas: width={t_width}, height={t_height}")
    t = trashCalendar.TrashCalendar(t_width, t_height, canvasConfig, trashConfig)
    updateTrashWidget(t)

    j_width = int(EDP_WIDTH * 0.5)
    j_height = int(EDP_HEIGHT*0.2)
    #print(f"Joke Canvas: width={j_width}, height={j_height}")
    j = jokes.Jokes(j_width, j_height, canvasConfig, jokesConfig)
    updateJokesWidget(j)

    db_black.addImage(w.canvas.img, (0,0))
    
    db_black.addImage(f2.canvas.img, (f1_width,w_height))
    db_black.addImage(f1.canvas.img, (0,w_height))
    
    db_black.addImage(t.canvas.img, (0,w_height+f1_height))
    db_black.addImage(j.canvas.img, (f1_width,w_height+f1_height))
    
    db_black.draw.line([(0,w_height),(EDP_WIDTH,w_height)], fill="black", width=1)    
    db_black.draw.line([(f1_width,w_height),(f1_width,w_height+f1_height)], fill="black", width=1)
    db_black.draw.line([(0,w_height+f1_height),(EDP_WIDTH,w_height+f1_height)], fill="black", width=1)
    db_black.draw.line([(t_width,w_height+f1_height),(t_width,EDP_HEIGHT)], fill="black", width=1)
    #db_black.saveImage("black.bmp")

    #epd.display(epd.getbuffer(db_black.img), epd.getbuffer(db_red.img))
    #time.sleep(2)

    #epd.sleep()

if __name__ == '__main__':
    main()