pragma Singleton

import qs.Commons

WeatherSource {
    cfg: Settings.data.weather
    onCfgChanged: refresh()
}
