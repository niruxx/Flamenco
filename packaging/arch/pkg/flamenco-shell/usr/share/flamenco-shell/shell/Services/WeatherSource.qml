import QtQuick
import Quickshell
import qs.Commons

// Open-Meteo (no API key). Geocodes the configured city, then fetches forecast.
Scope {
    id: root

    required property var cfg
    property bool ready: false
    property string place: ""
    property real temp: 0
    property int code: 0
    property bool isDay: true
    property real wind: 0
    property int humidity: 0
    property var daily: []      // [{ date, code, max, min, rain }]
    property var hourly: []     // next 12 hours: [{ time, temp, code, day, rain }]
    property real feelsLike: 0
    property string sunrise: ""  // ISO local time
    property string sunset: ""
    property date updated
    property real lat: NaN
    property real lon: NaN

    readonly property string unit: cfg.fahrenheit ? "°F" : "°C"
    readonly property string icon: iconFor(code, isDay)
    readonly property string description: describe(code)

    Connections {
        target: root.cfg
        function onCityChanged() { root.lat = NaN; root.refresh(); }
        function onFahrenheitChanged() { root.refresh(); }
        function onEnabledChanged() { root.refresh(); }
        function onForecastDaysChanged() { root.refresh(); }
    }
    Component.onCompleted: refresh()

    function get(url, cb) {
        const xhr = new XMLHttpRequest();
        xhr.onreadystatechange = () => {
            if (xhr.readyState !== XMLHttpRequest.DONE)
                return;
            if (xhr.status === 200) {
                try {
                    cb(JSON.parse(xhr.responseText));
                } catch (e) {}
            }
        };
        xhr.open("GET", url);
        xhr.send();
    }

    function refresh() {
        if (!cfg.enabled || !cfg.city)
            return;
        if (isNaN(lat)) {
            get("https://geocoding-api.open-meteo.com/v1/search?count=1&name=" + encodeURIComponent(cfg.city), d => {
                const r = d.results?.[0];
                if (!r)
                    return;
                root.lat = r.latitude;
                root.lon = r.longitude;
                root.place = r.name;
                root.fetch();
            });
        } else {
            fetch();
        }
    }

    function fetch() {
        const days = Math.max(1, Math.min(7, cfg.forecastDays || 5));
        const url = "https://api.open-meteo.com/v1/forecast?latitude=" + lat + "&longitude=" + lon
            + "&current=temperature_2m,apparent_temperature,weather_code,is_day,wind_speed_10m,relative_humidity_2m"
            + "&hourly=temperature_2m,weather_code,is_day,precipitation_probability&forecast_hours=12"
            + "&daily=weather_code,temperature_2m_max,temperature_2m_min,sunrise,sunset,precipitation_probability_max"
            + "&timezone=auto&forecast_days=" + days
            + (cfg.fahrenheit ? "&temperature_unit=fahrenheit&wind_speed_unit=mph" : "");
        get(url, d => {
            root.temp = d.current.temperature_2m;
            root.feelsLike = d.current.apparent_temperature;
            root.code = d.current.weather_code;
            root.isDay = d.current.is_day === 1;
            root.wind = d.current.wind_speed_10m;
            root.humidity = d.current.relative_humidity_2m;
            root.daily = d.daily.time.map((t, i) => ({
                        date: t,
                        code: d.daily.weather_code[i],
                        max: d.daily.temperature_2m_max[i],
                        min: d.daily.temperature_2m_min[i],
                        rain: d.daily.precipitation_probability_max?.[i] ?? 0
                    }));
            root.sunrise = d.daily.sunrise?.[0] ?? "";
            root.sunset = d.daily.sunset?.[0] ?? "";
            root.hourly = (d.hourly?.time ?? []).map((t, i) => ({
                        time: t,
                        temp: d.hourly.temperature_2m[i],
                        code: d.hourly.weather_code[i],
                        day: d.hourly.is_day[i] === 1,
                        rain: d.hourly.precipitation_probability?.[i] ?? 0
                    }));
            root.updated = new Date();
            root.ready = true;
        });
    }

    Timer {
        interval: 30 * 60000
        running: root.cfg.enabled
        repeat: true
        onTriggered: root.refresh()
    }

    function iconFor(c, day) {
        if (c === 0)
            return day ? "sunny" : "clear_night";
        if (c <= 2)
            return day ? "partly_cloudy_day" : "partly_cloudy_night";
        if (c === 3)
            return "cloud";
        if (c <= 48)
            return "foggy";
        if (c <= 67 || (c >= 80 && c <= 82))
            return "rainy";
        if (c <= 77 || c === 85 || c === 86)
            return "weather_snowy";
        return "thunderstorm";
    }

    function describe(c) {
        const m = { 0: I18n.tr("Clear"), 1: I18n.tr("Mostly clear"), 2: I18n.tr("Partly cloudy"), 3: I18n.tr("Overcast"), 45: I18n.tr("Fog"), 48: I18n.tr("Rime fog"), 51: I18n.tr("Light drizzle"), 53: I18n.tr("Drizzle"), 55: I18n.tr("Heavy drizzle"), 61: I18n.tr("Light rain"), 63: I18n.tr("Rain"), 65: I18n.tr("Heavy rain"), 71: I18n.tr("Light snow"), 73: I18n.tr("Snow"), 75: I18n.tr("Heavy snow"), 80: I18n.tr("Showers"), 81: I18n.tr("Showers"), 82: I18n.tr("Violent showers"), 95: I18n.tr("Thunderstorm"), 96: I18n.tr("Thunderstorm"), 99: I18n.tr("Thunderstorm") };
        return m[c] ?? "—";
    }
}
