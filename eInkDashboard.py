import os
import json
import locale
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

def main()->None:

    try:
        locale.setlocale(locale.LC_TIME, 'de_DE.UTF-8')
    except:
        print("Locale konnte nicht gesetzt werden. Wochentage werden möglicherweise nicht korrekt angezeigt.")
    
    db = canvas.Canvas(EDP_WIDTH, EDP_HEIGHT, canvasConfig, margins=10, bgcolor="white")

    w_width = EDP_WIDTH
    w_height = int(EDP_HEIGHT*0.4)
    #print(f"Weather Canvas: width={w_width}, height={w_height}")
    w = weather.Weather(w_width, w_height, canvasConfig, weatherConfig)
    w.fetch_weather_actual()
    #w.fetch_weather_forecast()
    w.load_weather_data_from_files()
    w.convert_forecast_to_dataframe()
    w.summarize_weather_forecast()
    w.print_weather_forecast(6)

    f1_width = int(EDP_WIDTH / 2)
    f1_height = int(EDP_HEIGHT*0.4)
    #print(f"Finance Chart (BTC) Canvas: width={f1_width}, height={f1_height}")
    f1 = financeChart.FinanceChart(f1_width, f1_height, canvasConfig, financeBtcConfig)
    f1.fetch_finance_data()
    #f1.load_finance_data_from_file()
    #f1.print_finance_data()
    #f1.save_finance_data()
    f1.plot_candle_chart()

    f2_width = int(EDP_WIDTH / 2)
    f2_height = int(EDP_HEIGHT*0.4)
    #print(f"Finance Chart (ETH) Canvas: width={f2_width}, height={f2_height}")
    f2 = financeChart.FinanceChart(f2_width, f2_height, canvasConfig, financeEthConfig)
    f2.fetch_finance_data()
    #f2.load_finance_data_from_file()
    #f2.print_finance_data()
    #f2.save_finance_data()
    f2.plot_candle_chart()

    t_width = int(EDP_WIDTH * 0.5)
    t_height = int(EDP_HEIGHT*0.2)
    #print(f"Trash Calendar Canvas: width={t_width}, height={t_height}")
    t = trashCalendar.TrashCalendar(t_width, t_height, canvasConfig, trashConfig)
    t.printTrashCalendar()

    j_width = int(EDP_WIDTH * 0.5)
    j_height = int(EDP_HEIGHT*0.2)
    #print(f"Joke Canvas: width={j_width}, height={j_height}")
    j = jokes.Jokes(j_width, j_height, canvasConfig)
    j.write_joke_on_canvas(0)

    db.addImage(w.canvas.img, (0,0))
    
    db.addImage(f2.canvas.img, (f1_width,w_height))
    db.addImage(f1.canvas.img, (0,w_height))
    
    db.addImage(t.canvas.img, (0,w_height+f1_height))
    db.addImage(j.canvas.img, (f1_width,w_height+f1_height))
    
    db.draw.line([(0,w_height),(EDP_WIDTH,w_height)], fill="black", width=1)    
    db.draw.line([(f1_width,w_height),(f1_width,w_height+f1_height)], fill="black", width=1)
    db.draw.line([(0,w_height+f1_height),(EDP_WIDTH,w_height+f1_height)], fill="black", width=1)
    db.draw.line([(t_width,w_height+f1_height),(t_width,EDP_HEIGHT)], fill="black", width=1)
    db.showImage()

if __name__ == '__main__':
    main()