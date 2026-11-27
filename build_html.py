#!/usr/bin/env python3
"""
build_html.py — Static HTML pre-generation for SEO/crawlability.

Reads index.html as a template and lang/*.json translation files,
generates per-language HTML files with correct <head> sections so
every visitor (Googlebot, AI crawlers, humans) sees content-rich HTML.

Output: dist/index.html (Tajik), dist/en/index.html (EN), dist/ru/index.html (RU)

Usage: python build_html.py
"""

import datetime
import glob
import html as html_mod
import json
import os
import re
import shutil
import sys

SITE_BASE = "https://allergy.tj"
SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
DIST_DIR = os.path.join(SCRIPT_DIR, "dist")

LANG_CONFIG = {
    "tj": {
        "html_lang": "tg",
        "url_prefix": "/",
        "og_image": "/og-image.png",
        "out_path": "index.html",
    },
    "en": {
        "html_lang": "en",
        "url_prefix": "/en/",
        "og_image": "/og-image-en.png",
        "out_path": "en/index.html",
    },
    "ru": {
        "html_lang": "ru",
        "url_prefix": "/ru/",
        "og_image": "/og-image-ru.png",
        "out_path": "ru/index.html",
    },
}

FAQ_DATA = [
    {
        "q": {
            "en": "Is there pollen monitoring in Tajikistan?",
            "ru": "Есть ли мониторинг пыльцы в Таджикистане?",
            "tj": "Дар Тоҷикистон мониторинги гардолуд ҳаст?",
        },
        "a": {
            "en": "Based on our research as of 2026, we have not been able to identify any public pollen monitoring stations in Tajikistan. AllergyTJ estimates pollen risk by combining a seasonal calendar of known allergenic flora with live weather data, and also provides real-time air quality monitoring (US AQI) via EU Copernicus CAMS satellite data.",
            "ru": "По данным нашего исследования на 2026 год, в Таджикистане не удалось обнаружить ни одной публичной станции мониторинга пыльцы. AllergyTJ оценивает риск пыльцы, сочетая сезонный календарь известных аллергенных растений с данными погоды, а также предоставляет мониторинг качества воздуха (US AQI) на основе спутниковых данных EU Copernicus CAMS.",
            "tj": "Тибқи таҳқиқоти мо дар соли 2026, мо дар Тоҷикистон ягон истгоҳи мониторинги гардолуди оммавӣ пайдо карда натавонистем. AllergyTJ хатари гардолудро бо истифода аз тақвими мавсимии растаниҳои аллергенӣ ва маълумоти обу ҳавои зинда баҳо медиҳад, инчунин мониторинги сифати ҳаво (US AQI) тавассути маълумоти моҳворагии EU Copernicus CAMS пешниҳод мекунад.",
        },
    },
    {
        "q": {
            "en": "What are the main allergens in Tajikistan?",
            "ru": "Какие основные аллергены в Таджикистане?",
            "tj": "Аллергенҳои асосӣ дар Тоҷикистон кадомҳоянд?",
        },
        "a": {
            "en": "The main allergenic plants in Tajikistan include poplar and cottonwood (March-May), willow and birch (March-May), grasses (May-July), mugwort/Artemisia (July-September), and chenopod/pigweed (June-September). Poplar is the dominant urban tree and a heavy pollen producer.",
            "ru": "Основные аллергенные растения Таджикистана: тополь (март-май), ива и берёза (март-май), злаки (май-июль), полынь (июль-сентябрь) и марь/лебеда (июнь-сентябрь). Тополь — доминирующее городское дерево и сильный источник пыльцы.",
            "tj": "Растаниҳои аллергении асосии Тоҷикистон: сафедор (март-май), бед ва тӯс (март-май), алафҳо (май-июл), шӯрхок/Artemisia (июл-сентябр) ва лӯбиёи саҳроӣ (июн-сентябр). Сафедор дарахти шаҳрии асосӣ ва манбаи зиёди гардолуд аст.",
        },
    },
    {
        "q": {
            "en": "When is pollen season in Dushanbe?",
            "ru": "Когда сезон пыльцы в Душанбе?",
            "tj": "Мавсими гардолуд дар Душанбе кай аст?",
        },
        "a": {
            "en": "Pollen season in Dushanbe typically runs from late February through October. Tree pollen (poplar, willow, plane tree) peaks in April, grass pollen peaks in June, and weed pollen (mugwort, chenopod) peaks in August-September.",
            "ru": "Сезон пыльцы в Душанбе обычно длится с конца февраля по октябрь. Пыльца деревьев (тополь, ива, платан) достигает пика в апреле, злаков — в июне, а сорных трав (полынь, марь) — в августе-сентябре.",
            "tj": "Мавсими гардолуд дар Душанбе одатан аз охири феврал то октябр давом мекунад. Гардолуди дарахтон (сафедор, бед, чинор) дар апрел ба авҷ мерасад, алафҳо дар июн ва алафҳои бегона (шӯрхок, лӯбиё) дар август-сентябр.",
        },
    },
    {
        "q": {
            "en": "How does AllergyTJ calculate pollen risk?",
            "ru": "Как AllergyTJ рассчитывает риск пыльцы?",
            "tj": "AllergyTJ хатари гардолудро чӣ тавр ҳисоб мекунад?",
        },
        "a": {
            "en": "AllergyTJ combines a seasonal pollen calendar for Tajikistan's allergenic flora with live weather data. Temperature, humidity, wind speed, and precipitation adjust the seasonal baseline: hot, dry, windy conditions increase risk, while rain and cold suppress it. The result is a score from 0 to 4 (None to Very High).",
            "ru": "AllergyTJ сочетает сезонный календарь пыльцы аллергенных растений Таджикистана с данными погоды в реальном времени. Температура, влажность, скорость ветра и осадки корректируют сезонную базу: жаркие, сухие, ветреные условия повышают риск, а дождь и холод подавляют его. Результат — оценка от 0 до 4 (Нет риска — Очень высокий).",
            "tj": "AllergyTJ тақвими мавсимии гардолуди растаниҳои аллергении Тоҷикистонро бо маълумоти обу ҳаво дар вақти воқеӣ якҷоя мекунад. Ҳарорат, намнокӣ, суръати шамол ва боришот сатҳи мавсимиро танзим мекунанд: шароити гарм, хушк ва шамолӣ хатарро зиёд мекунад, боришот ва хунукӣ онро паст мекунад. Натиҷа — баҳо аз 0 то 4 (Нест то Хеле баланд).",
        },
    },
    {
        "q": {
            "en": "Can pollen allergies cause food reactions?",
            "ru": "Может ли аллергия на пыльцу вызвать реакцию на продукты?",
            "tj": "Оё аллергияи гардолуд метавонад реаксия ба ғизо эҷод кунад?",
        },
        "a": {
            "en": "Yes — a condition called Oral Allergy Syndrome (OAS) means proteins in certain foods resemble pollen allergens. Birch pollen allergy can cross-react with apples, cherries, and apricots. Mugwort (Artemisia) allergy may trigger reactions to celery, cumin, and coriander. Grass pollen cross-reacts with wheat and melons. AllergyTJ includes a Cross-Reactivity Guide covering foods commonly eaten in Tajikistan.",
            "ru": "Да — состояние, называемое оральным аллергическим синдромом (ОАС), означает, что белки некоторых продуктов похожи на аллергены пыльцы. Аллергия на берёзу может вызвать реакцию на яблоки, вишню и абрикосы. Аллергия на полынь — на сельдерей, тмин и кориандр. Злаковая пыльца перекрёстно реагирует с пшеницей и дынями. AllergyTJ включает руководство по перекрёстной реактивности с продуктами, распространёнными в Таджикистане.",
            "tj": "Бале — ҳолате бо номи синдроми аллергияи даҳонӣ (OAS) маънои онро дорад, ки сафедаҳои баъзе ғизоҳо ба аллергенҳои гардолуд монанданд. Аллергияи тӯс метавонад бо себ, олуболу ва зардолу реаксия диҳад. Аллергияи шӯрхок метавонад бо карафс, зира ва кашниз реаксия эҷод кунад. Гардолуди алаф бо гандум ва харбуза реаксияи мутақобил медиҳад. AllergyTJ дастури реаксияи мутақобилро бо ғизоҳои маъмули Тоҷикистон дар бар мегирад.",
        },
    },
    {
        "q": {
            "en": "How does air quality affect allergies in Tajikistan?",
            "ru": "Как качество воздуха влияет на аллергию в Таджикистане?",
            "tj": "Сифати ҳаво чӣ тавр ба аллергия дар Тоҷикистон таъсир мерасонад?",
        },
        "a": {
            "en": "Poor air quality worsens allergy symptoms. PM2.5 and PM10 particles can carry pollen fragments deep into the lungs, and ozone inflames airways. AllergyTJ shows real-time US AQI with a breakdown of 6 pollutants (ozone, PM2.5, PM10, NO₂, SO₂, CO) using data from the Copernicus Atmosphere Monitoring Service (CAMS).",
            "ru": "Плохое качество воздуха усугубляет симптомы аллергии. Частицы PM2.5 и PM10 могут переносить фрагменты пыльцы глубоко в лёгкие, а озон воспаляет дыхательные пути. AllergyTJ показывает US AQI в реальном времени с разбивкой по 6 загрязнителям (озон, PM2.5, PM10, NO₂, SO₂, CO) с использованием данных Copernicus (CAMS).",
            "tj": "Сифати бади ҳаво аломатҳои аллергияро бадтар мекунад. Зарраҳои PM2.5 ва PM10 метавонанд порчаҳои гардолудро ба қаъри шуш интиқол диҳанд ва озон роҳҳои нафасро илтиҳоб мекунад. AllergyTJ US AQI-ро дар вақти воқеӣ бо тақсимоти 6 ифлоскунанда (озон, PM2.5, PM10, NO₂, SO₂, CO) бо истифода аз маълумоти Copernicus (CAMS) нишон медиҳад.",
        },
    },
    {
        "q": {
            "en": "Does pollen risk vary by region in Tajikistan?",
            "ru": "Различается ли риск пыльцы по регионам Таджикистана?",
            "tj": "Оё хатари гардолуд аз рӯи минтақаҳои Тоҷикистон фарқ мекунад?",
        },
        "a": {
            "en": "Yes, significantly. Tajikistan has five distinct vegetation zones: Dushanbe/DRS (urban, poplar-heavy), Khatlon (agricultural lowlands, higher grass pollen), Sughd (Ferghana Valley, mixed orchards), GBAO/Pamir (sparse alpine vegetation, much lower pollen), and mountain valleys. AllergyTJ adjusts risk scores using regional multipliers and elevation-based bloom timing via Hopkins' Bioclimatic Law.",
            "ru": "Да, существенно. В Таджикистане пять различных зон растительности: Душанбе/РРП (городская, много тополей), Хатлон (сельскохозяйственные низины, больше злаковой пыльцы), Согд (Ферганская долина, смешанные сады), ГБАО/Памир (скудная альпийская растительность, значительно меньше пыльцы) и горные долины. AllergyTJ корректирует оценки риска с помощью региональных коэффициентов и высотной корректировки цветения по закону Хопкинса.",
            "tj": "Бале, хеле зиёд. Тоҷикистон панҷ минтақаи алоҳидаи растаниҳо дорад: Душанбе/НТҶ (шаҳрӣ, сафедори зиёд), Хатлон (пастии кишоварзӣ, гардолуди алаф зиёдтар), Суғд (водии Фарғона, боғҳои омехта), ВМКБ/Помир (растаниҳои кӯҳии кам, гардолуд хеле камтар) ва водиҳои кӯҳӣ. AllergyTJ баҳои хатарро бо зарибҳои минтақавӣ ва вақти гулкунии баландӣ тибқи Қонуни биоиқлимии Хопкинс танзим мекунад.",
        },
    },
    {
        "q": {
            "en": "Can I use AllergyTJ offline?",
            "ru": "Можно ли использовать AllergyTJ без интернета?",
            "tj": "Оё AllergyTJ-ро бе интернет истифода бурдан мумкин аст?",
        },
        "a": {
            "en": "AllergyTJ is a Progressive Web App (PWA) that can be installed on your phone or desktop. Once installed, the app loads from cache even without internet. Offline mode shows seasonal pollen estimates without live weather adjustment. Full functionality resumes when connectivity returns.",
            "ru": "AllergyTJ — это прогрессивное веб-приложение (PWA), которое можно установить на телефон или компьютер. После установки приложение загружается из кэша даже без интернета. В офлайн-режиме показываются сезонные оценки пыльцы без корректировки по погоде. Полная функциональность возобновляется при восстановлении связи.",
            "tj": "AllergyTJ як барномаи веби пешқадам (PWA) аст, ки онро дар телефон ё компютер насб кардан мумкин аст. Пас аз насб, барнома аз кэш бе интернет ҳам кор мекунад. Режими офлайн баҳои мавсимии гардолудро бе танзими обу ҳаво нишон медиҳад. Функсияи пурра ҳангоми барқарорӣ интернет барқарор мешавад.",
        },
    },
    {
        "q": {
            "en": "What is the air quality in Dushanbe today?",
            "ru": "Какое качество воздуха в Душанбе сегодня?",
            "tj": "Сифати ҳаво дар Душанбе имрӯз чӣ гуна аст?",
        },
        "a": {
            "en": "AllergyTJ shows real-time air quality data for Dushanbe and 29 other cities in Tajikistan using the US AQI scale. Data comes from the Copernicus Atmosphere Monitoring Service (CAMS) and includes six pollutants: PM2.5, PM10, ozone (O₃), nitrogen dioxide (NO₂), sulfur dioxide (SO₂), and carbon monoxide (CO). Check the dashboard for the current AQI reading and per-pollutant breakdown.",
            "ru": "AllergyTJ показывает данные о качестве воздуха в Душанбе и 29 других городах Таджикистана в реальном времени по шкале US AQI. Данные поступают из Copernicus (CAMS) и включают шесть загрязнителей: PM2.5, PM10, озон (O₃), диоксид азота (NO₂), диоксид серы (SO₂) и угарный газ (CO). Проверьте панель для текущего показателя AQI и разбивки по загрязнителям.",
            "tj": "AllergyTJ маълумоти сифати ҳаворо барои Душанбе ва 29 шаҳри дигари Тоҷикистон дар вақти воқеӣ тибқи шкалаи US AQI нишон медиҳад. Маълумот аз Copernicus (CAMS) меояд ва шаш ифлоскунандаро дар бар мегирад: PM2.5, PM10, озон (O₃), диоксиди нитроген (NO₂), диоксиди сулфур (SO₂) ва монооксиди карбон (CO). Панелро барои хониши ҷории AQI ва тақсимоти ифлоскунандаҳо санҷед.",
        },
    },
    {
        "q": {
            "en": "Where can I check AQI in Tajikistan?",
            "ru": "Где можно проверить AQI в Таджикистане?",
            "tj": "AQI-ро дар Тоҷикистон дар куҷо санҷидан мумкин аст?",
        },
        "a": {
            "en": "AllergyTJ provides US AQI for 30 cities across Tajikistan, including Dushanbe, Khujand, Bokhtar, Kulob, and Khorog, using the Copernicus Atmosphere Monitoring Service (CAMS) satellite-based model so every city is covered the same way. Ground-station readings for several cities are published at airquality.meteo.tj. The app shows the composite AQI and a breakdown of all six pollutants.",
            "ru": "AllergyTJ показывает US AQI для 30 городов Таджикистана, включая Душанбе, Худжанд, Бохтар, Куляб и Хорог, на основе спутниковой атмосферной модели Copernicus (CAMS), которая одинаково охватывает все города. Данные наземных станций по ряду городов публикуются на airquality.meteo.tj. Приложение показывает общий AQI и разбивку по всем шести загрязнителям.",
            "tj": "AllergyTJ US AQI-ро барои 30 шаҳри Тоҷикистон, аз ҷумла Душанбе, Хуҷанд, Бохтар, Кӯлоб ва Хоруғ, дар асоси модели атмосфераи маҳворавии Copernicus (CAMS) нишон медиҳад, ки ҳамаи шаҳрҳоро якхела фаро мегирад. Маълумоти истгоҳҳои заминӣ барои якчанд шаҳр дар airquality.meteo.tj нашр мешавад. Барнома AQI-и умумӣ ва тақсимоти ҳамаи шаш ифлоскунандаро нишон медиҳад.",
        },
    },
    {
        "q": {
            "en": "Is air pollution bad in Tajikistan?",
            "ru": "Серьёзна ли проблема загрязнения воздуха в Таджикистане?",
            "tj": "Оё ифлосшавии ҳаво дар Тоҷикистон бад аст?",
        },
        "a": {
            "en": "Air quality in Tajikistan varies by season and location. Winter months often see elevated PM2.5 from heating and vehicle emissions in urban areas like Dushanbe. Summer can bring high ground-level ozone, especially at altitude. Agricultural burning in Khatlon and dust from arid regions also contribute. AllergyTJ tracks six pollutants in real time across 30 cities to help residents monitor conditions.",
            "ru": "Качество воздуха в Таджикистане зависит от сезона и местоположения. Зимой часто наблюдается повышенный PM2.5 от отопления и автомобилей в городах, таких как Душанбе. Летом может быть высокий приземный озон, особенно на высоте. Сельскохозяйственные сжигания в Хатлоне и пыль из засушливых регионов также вносят вклад. AllergyTJ отслеживает шесть загрязнителей в реальном времени по 30 городам.",
            "tj": "Сифати ҳаво дар Тоҷикистон аз рӯи мавсим ва ҷойгиршавӣ фарқ мекунад. Моҳҳои зимистон аксар вақт PM2.5-и баланд аз гармкунӣ ва партовҳои нақлиёт дар шаҳрҳо мисли Душанбе мушоҳида мешавад. Тобистон метавонад озони заминии баланд орад, махсусан дар баландӣ. Сӯзонидани кишоварзӣ дар Хатлон ва чанг аз минтақаҳои хушк низ саҳм мегузоранд. AllergyTJ шаш ифлоскунандаро дар вақти воқеӣ дар 30 шаҳр пайгирӣ мекунад.",
        },
    },
    {
        "q": {
            "en": "What are the most common allergies in Central Asia?",
            "ru": "Какие самые распространённые аллергии в Центральной Азии?",
            "tj": "Аллергияҳои маъмултарин дар Осиёи Марказӣ кадомҳоянд?",
        },
        "a": {
            "en": "In Tajikistan and Central Asia, the most common seasonal allergies are caused by poplar and cottonwood pollen (March–May), grasses (May–July), and mugwort/Artemisia (July–September). Poplar trees line most urban streets in Dushanbe and other cities. Chenopod (goosefoot) is also significant in agricultural lowlands like Khatlon. Desert dust can worsen symptoms year-round.",
            "ru": "В Таджикистане и Центральной Азии самые распространённые сезонные аллергии вызваны пыльцой тополя (март-май), злаков (май-июль) и полыни (июль-сентябрь). Тополя растут вдоль большинства городских улиц Душанбе и других городов. Марь (лебеда) также значительна в сельскохозяйственных низинах Хатлона. Пустынная пыль может усугублять симптомы круглый год.",
            "tj": "Дар Тоҷикистон ва Осиёи Марказӣ аллергияҳои мавсимии маъмултарин аз гардолуди сафедор (март-май), алафҳо (май-июл) ва шӯрхок/Artemisia (июл-сентябр) ба вуҷуд меоянд. Сафедорҳо дар аксари кӯчаҳои шаҳрии Душанбе ва дигар шаҳрҳо мерӯянд. Лӯбиёи саҳроӣ низ дар пастиҳои кишоварзии Хатлон муҳим аст. Чанги биёбон метавонад аломатҳоро дар тамоми сол бадтар кунад.",
        },
    },
    {
        "q": {
            "en": "How does AllergyTJ calculate and display air quality data?",
            "ru": "Как AllergyTJ рассчитывает и отображает данные о качестве воздуха?",
            "tj": "AllergyTJ маълумоти сифати ҳаворо чӣ тавр ҳисоб ва намоиш медиҳад?",
        },
        "a": {
            "en": "AllergyTJ uses AQI data from the Copernicus Atmosphere Monitoring Service (CAMS), a satellite-based atmospheric model with 45 km grid resolution updated every 12 hours, used here for uniform coverage of all 30 cities. Ground-station readings for several cities are published at airquality.meteo.tj. The composite US AQI shown is the highest sub-index across six pollutants (PM2.5, PM10, O₃, NO₂, SO₂, CO). PM2.5 is compared against the WHO 2021 24-hour guideline (15 µg/m³) and annual target (5 µg/m³). Most of Central Asia exceeds the annual target year-round due to regional dust and arid climate. Because CAMS models a regional average across 45 km grid cells, street-level air quality near roads and construction can be significantly worse than the satellite estimate.",
            "ru": "AllergyTJ использует данные AQI из Copernicus (CAMS), спутниковой модели атмосферы с разрешением 45 км, обновляемой каждые 12 часов, для единообразного охвата всех 30 городов. Данные наземных станций по ряду городов публикуются на airquality.meteo.tj. Показанный US AQI — наивысший подиндекс среди шести загрязнителей (PM2.5, PM10, O₃, NO₂, SO₂, CO). PM2.5 сравнивается с рекомендациями ВОЗ 2021: суточная норма (15 мкг/м³) и годовая цель (5 мкг/м³). Большая часть Центральной Азии превышает годовую цель круглый год из-за пыли и засушливого климата. CAMS моделирует среднее по ячейке 45 км, поэтому реальное качество воздуха вблизи дорог может быть значительно хуже.",
            "tj": "AllergyTJ маълумоти AQI-ро аз Copernicus (CAMS), модели атмосфераи маҳворавӣ бо ҳалли 45 км, ки ҳар 12 соат навсозӣ мешавад, барои фарогирии якхелаи ҳамаи 30 шаҳр истифода мебарад. Маълумоти истгоҳҳои заминӣ барои якчанд шаҳр дар airquality.meteo.tj нашр мешавад. US AQI-и нишондодашуда болотарин зериндекс аз миёни шаш ифлоскунанда (PM2.5, PM10, O₃, NO₂, SO₂, CO) аст. PM2.5 бо дастури СҶС 2021 муқоиса мешавад: меъёри 24-соата (15 мкг/м³) ва ҳадафи солона (5 мкг/м³). Аксари Осиёи Марказӣ ҳадафи солонаро дар тамоми сол аз сабаби чанг ва иқлими хушк зиёд мекунад. CAMS миёнаро дар ячейкаи 45 км модел мекунад, бинобар ин сифати воқеии ҳаво дар наздикии роҳҳо метавонад хеле бадтар бошад.",
        },
    },
]

BREADCRUMB_LABELS = {
    "en": {"home": "AllergyTJ", "dashboard": "Dashboard", "forecast": "Forecast", "regions": "Regions", "insights": "Insights"},
    "ru": {"home": "AllergyTJ", "dashboard": "Панель", "forecast": "Прогноз", "regions": "Регионы", "insights": "Полезное"},
    "tj": {"home": "AllergyTJ", "dashboard": "Асосӣ", "forecast": "Пешгӯӣ", "regions": "Минтақаҳо", "insights": "Маълумот"},
}


def load_translations(lang):
    path = os.path.join(SCRIPT_DIR, "lang", f"{lang}.json")
    with open(path, encoding="utf-8") as f:
        return json.load(f)


def read_template():
    path = os.path.join(SCRIPT_DIR, "index.html")
    with open(path, encoding="utf-8") as f:
        return f.read()


def t(translations, key):
    return translations.get(key, key)


def build_faq_jsonld(lang):
    entities = []
    for faq in FAQ_DATA:
        entities.append({
            "@type": "Question",
            "name": faq["q"][lang],
            "acceptedAnswer": {
                "@type": "Answer",
                "text": faq["a"][lang],
            },
        })
    return json.dumps(
        {"@context": "https://schema.org", "@type": "FAQPage", "mainEntity": entities},
        ensure_ascii=False,
        indent=2,
    )


def build_breadcrumb_jsonld(lang):
    cfg = LANG_CONFIG[lang]
    labels = BREADCRUMB_LABELS[lang]
    prefix = "" if lang == "tj" else f"/{lang}"
    items = [
        {"@type": "ListItem", "position": 1, "name": labels["home"], "item": f"{SITE_BASE}{cfg['url_prefix']}"},
        {"@type": "ListItem", "position": 2, "name": labels["dashboard"], "item": f"{SITE_BASE}{prefix}/"},
    ]
    return json.dumps(
        {"@context": "https://schema.org", "@type": "BreadcrumbList", "itemListElement": items},
        ensure_ascii=False,
        indent=2,
    )


def replace_html_lang(html, lang):
    cfg = LANG_CONFIG[lang]
    return re.sub(r'<html\s+lang="[^"]*"', f'<html lang="{cfg["html_lang"]}"', html)


def replace_title(html, tr):
    title_text = t(tr, "title")
    html = re.sub(r"<title>[^<]*</title>", f"<title>{title_text}</title>", html)
    return html


def replace_meta(html, attr_match, new_content):
    """Replace content attribute of a meta tag identified by attr_match string."""
    pattern = re.compile(
        r'(<meta\s[^>]*?' + re.escape(attr_match) + r'[^>]*?\s+content=")[^"]*(")',
        re.IGNORECASE,
    )
    if not pattern.search(html):
        pattern = re.compile(
            r'(<meta\s[^>]*?content=")[^"]*("[^>]*?' + re.escape(attr_match) + r")",
            re.IGNORECASE,
        )
    return pattern.sub(lambda m: m.group(1) + new_content + m.group(2), html)


def replace_meta_by_id(html, elem_id, new_content):
    """Replace content attribute of a meta tag identified by its id."""
    pattern = re.compile(
        r'(<meta\s[^>]*?id="' + re.escape(elem_id) + r'"[^>]*?\s+content=")[^"]*(")',
        re.IGNORECASE,
    )
    if not pattern.search(html):
        pattern = re.compile(
            r'(<meta\s[^>]*?content=")[^"]*("[^>]*?id="' + re.escape(elem_id) + r'")',
            re.IGNORECASE,
        )
    return pattern.sub(lambda m: m.group(1) + new_content + m.group(2), html)


def replace_link_canonical(html, lang):
    cfg = LANG_CONFIG[lang]
    url = SITE_BASE + cfg["url_prefix"]
    return re.sub(
        r'(<link\s+rel="canonical"\s+href=")[^"]*(")',
        lambda m: m.group(1) + url + m.group(2),
        html,
    )


def replace_og_url(html, lang):
    cfg = LANG_CONFIG[lang]
    url = SITE_BASE + cfg["url_prefix"]
    return replace_meta(html, 'property="og:url"', url)


def replace_og_locale(html, lang):
    cfg = LANG_CONFIG[lang]
    return replace_meta(html, 'property="og:locale"', cfg["html_lang"])


def replace_og_image(html, lang):
    cfg = LANG_CONFIG[lang]
    img_url = SITE_BASE + cfg["og_image"]
    html = replace_meta_by_id(html, "og-image", img_url)
    html = replace_meta_by_id(html, "twitter-image", img_url)
    return html


def replace_jsonld_faq(html, lang):
    faq_json = build_faq_jsonld(lang)
    pattern = re.compile(
        r'(<script\s+type="application/ld\+json"\s+id="faqld">).*?(</script>)',
        re.DOTALL,
    )
    return pattern.sub(lambda m: m.group(1) + "\n" + faq_json + "\n" + m.group(2), html)


def replace_jsonld_breadcrumb(html, lang):
    bc_json = build_breadcrumb_jsonld(lang)
    pattern = re.compile(
        r'(<script\s+type="application/ld\+json"\s+id="breadcrumbld">).*?(</script>)',
        re.DOTALL,
    )
    return pattern.sub(lambda m: m.group(1) + "\n" + bc_json + "\n" + m.group(2), html)


def transform_head(html, lang, tr):
    cfg = LANG_CONFIG[lang]
    desc = t(tr, "meta.desc")
    keywords = t(tr, "meta.keywords")
    og_title = t(tr, "og.title")

    html = replace_html_lang(html, lang)
    html = replace_title(html, tr)

    # Meta description + keywords
    html = replace_meta_by_id(html, "meta-desc", desc)
    html = replace_meta_by_id(html, "meta-keywords", keywords)

    # OG tags
    html = replace_meta_by_id(html, "og-title", og_title)
    html = replace_meta_by_id(html, "og-desc", desc)
    html = replace_meta_by_id(html, "og-image-alt", og_title)
    html = replace_og_url(html, lang)
    html = replace_og_locale(html, lang)
    html = replace_og_image(html, lang)

    # Twitter tags
    html = replace_meta_by_id(html, "twitter-title", og_title)
    html = replace_meta_by_id(html, "twitter-desc", desc)

    # Canonical + hreflang (hreflang links are static — they always point to all 3)
    html = replace_link_canonical(html, lang)

    # JSON-LD
    html = replace_jsonld_faq(html, lang)
    html = replace_jsonld_breadcrumb(html, lang)

    return html


# ── Pre-rendered body content ──

CITIES_DATA = [
    {"idx": 0, "region": "khatlon", "elev": 390, "lat": 37.5882, "lng": 68.6589},
    {"idx": 1, "region": "khatlon", "elev": 430, "lat": 37.8364, "lng": 68.7650},
    {"idx": 2, "region": "sughd", "elev": 300, "lat": 40.2342, "lng": 69.6948},
    {"idx": 3, "region": "khatlon", "elev": 649, "lat": 38.0975, "lng": 69.3341},
    {"idx": 4, "region": "drs", "elev": 800, "lat": 38.5598, "lng": 68.7740},
    {"idx": 5, "region": "khatlon", "elev": 450, "lat": 37.4922, "lng": 69.4036},
    {"idx": 6, "region": "sughd", "elev": 400, "lat": 40.2187, "lng": 69.7247},
    {"idx": 7, "region": "sughd", "elev": 347, "lat": 40.2647, "lng": 69.7894},
    {"idx": 8, "region": "khatlon", "elev": 440, "lat": 37.6567, "lng": 69.6292},
    {"idx": 9, "region": "drs", "elev": 802, "lat": 38.5253, "lng": 68.5514},
    {"idx": 10, "region": "sughd", "elev": 863, "lat": 40.1265, "lng": 70.6253},
    {"idx": 11, "region": "gbao", "elev": 2535, "lat": 36.7167, "lng": 71.6167},
    {"idx": 12, "region": "sughd", "elev": 992, "lat": 39.9142, "lng": 69.0033},
    {"idx": 13, "region": "gbao", "elev": 2200, "lat": 37.5383, "lng": 71.5128},
    {"idx": 14, "region": "sughd", "elev": 300, "lat": 40.2833, "lng": 69.6333},
    {"idx": 15, "region": "sughd", "elev": 410, "lat": 40.2982, "lng": 70.4194},
    {"idx": 16, "region": "khatlon", "elev": 580, "lat": 37.9139, "lng": 69.8028},
    {"idx": 17, "region": "gbao", "elev": 3618, "lat": 38.1702, "lng": 73.9667},
    {"idx": 18, "region": "khatlon", "elev": 885, "lat": 38.3833, "lng": 69.3167},
    {"idx": 19, "region": "valleys", "elev": 1348, "lat": 38.7173, "lng": 69.7088},
    {"idx": 20, "region": "sughd", "elev": 996, "lat": 39.4952, "lng": 67.6093},
    {"idx": 21, "region": "valleys", "elev": 1355, "lat": 39.0287, "lng": 70.3745},
    {"idx": 22, "region": "valleys", "elev": 1230, "lat": 38.7826, "lng": 69.8708},
    {"idx": 23, "region": "khatlon", "elev": 367, "lat": 37.4000, "lng": 67.8333},
    {"idx": 24, "region": "sughd", "elev": 350, "lat": 40.1522, "lng": 69.3708},
    {"idx": 25, "region": "drs", "elev": 708, "lat": 38.5065, "lng": 68.2248},
    {"idx": 26, "region": "drs", "elev": 870, "lat": 38.5563, "lng": 69.0135},
    {"idx": 27, "region": "khatlon", "elev": 426, "lat": 37.7149, "lng": 68.8346},
    {"idx": 28, "region": "khatlon", "elev": 475, "lat": 37.8040, "lng": 69.6442},
    {"idx": 29, "region": "khatlon", "elev": 655, "lat": 38.3167, "lng": 69.0833},
]

SEASONAL_DATA = [
    {"key": "cal.0", "cat": "tree",  "months": [0,1,3,4,3,1,0,0,0,0,0,0]},
    {"key": "cal.1", "cat": "tree",  "months": [0,1,2,3,2,0,0,0,0,0,0,0]},
    {"key": "cal.2", "cat": "tree",  "months": [0,0,2,3,2,0,0,0,0,0,0,0]},
    {"key": "cal.3", "cat": "tree",  "months": [0,0,1,3,3,1,0,0,0,0,0,0]},
    {"key": "cal.4", "cat": "tree",  "months": [0,0,0,2,3,2,0,0,0,0,0,0]},
    {"key": "cal.5", "cat": "grass", "months": [0,0,0,1,3,4,3,1,0,0,0,0]},
    {"key": "cal.6", "cat": "weed",  "months": [0,0,0,0,0,1,2,4,4,2,0,0]},
    {"key": "cal.7", "cat": "weed",  "months": [0,0,0,0,0,1,3,4,3,1,0,0]},
    {"key": "cal.8", "cat": "weed",  "months": [0,0,0,0,0,0,1,3,3,1,0,0]},
]

INTENSITY_LABELS = {
    "en": ["—", "Low", "Moderate", "High", "Very High"],
    "ru": ["—", "Низкий", "Умеренный", "Высокий", "Очень высокий"],
    "tj": ["—", "Паст", "Мӯътадил", "Баланд", "Хеле баланд"],
}

# Capital region first, then by population
REGION_ORDER = ["drs", "sughd", "khatlon", "valleys", "gbao"]


CAT_LABELS = {
    "tree": {"en": "Tree", "ru": "Дерево", "tj": "Дарахт"},
    "grass": {"en": "Grass", "ru": "Злак", "tj": "Алаф"},
    "weed": {"en": "Weed", "ru": "Сорняк", "tj": "Бегона"},
}


def _h(text):
    """HTML-escape text content."""
    return html_mod.escape(str(text), quote=False)


def translate_body(html, tr):
    """Replace text content of elements with data-i18n attributes."""
    def _replace(m):
        prefix = m.group(1)
        key = m.group(2)
        translated = tr.get(key)
        if translated is None:
            return m.group(0)
        return prefix + _h(translated) + "</"
    return re.sub(
        r'(data-i18n="([^"]+)"[^>]*>)[^<]*</',
        _replace,
        html,
    )


def replace_h1_city_name(html, tr, city_idx):
    """Replace the pre-rendered H1 with the correct city name + translated label."""
    city_name = get_city_name(tr, city_idx)
    pollen_label = t(tr, "dash.pollenAndAir")
    new_text = _h(city_name) + " | " + _h(pollen_label)
    return re.sub(
        r'(<h1[^>]*id="dash-city-name"[^>]*>)[^<]*(</h1>)',
        lambda m: m.group(1) + new_text + m.group(2),
        html,
    )


TJ_ALPHA = "АБВГҒДЕЁЖЗИӢЙКЛМНОПРСТУӮФХҲЧҶШЪЭЮЯ"


def _tj_sort_key(name):
    """Sort key using Tajik alphabet order."""
    return [TJ_ALPHA.index(c.upper()) if c.upper() in TJ_ALPHA else ord(c) + 1000
            for c in name]


def translate_options(html, tr, lang="tj"):
    """Translate <option> text inside the city-select dropdown and sort alphabetically."""
    select_match = re.search(
        r'(<select\s+id="city-select"[^>]*>)(.*?)(</select>)',
        html,
        re.DOTALL,
    )
    if not select_match:
        return html
    select_inner = select_match.group(2)
    # Extract all options, translate, collect as (translated_text, full_tag)
    options = []
    for m in re.finditer(r'<option\s+([^>]*)>([^<]*)</option>', select_inner):
        attrs = m.group(1)
        idx_match = re.search(r'data-idx="(\d+)"', attrs)
        idx = int(idx_match.group(1)) if idx_match else len(options)
        city_name = tr.get(f"city.{idx}", m.group(2))
        options.append((city_name, f"<option {attrs}>{_h(city_name)}</option>"))
    # Sort: Tajik uses custom alphabet key, others use default string sort
    if lang == "tj":
        options.sort(key=lambda x: _tj_sort_key(x[0]))
    else:
        options.sort(key=lambda x: x[0])
    new_inner = "\n      " + "\n      ".join(tag for _, tag in options) + "\n    "
    return html[:select_match.start(2)] + new_inner + html[select_match.end(2):]










# ── Designed content sections (slotted into the template) ──
#
# index.html has <!-- @name: ... --> placeholders. fill_slot() replaces one with
# content wrapped in start/end markers, so a city page built from a home page can
# swap the same slot again.

def fill_slot(html, name, content):
    start, end = f"<!-- @{name}:start -->", f"<!-- @{name}:end -->"
    block = f"{start}\n{content}\n{end}"
    if start in html:
        return re.sub(re.escape(start) + r".*?" + re.escape(end), lambda m: block, html, count=1, flags=re.DOTALL)
    return re.sub(r"<!-- @" + re.escape(name) + r":[^>]*-->", lambda m: block, html, count=1)


def city_href(lang, idx):
    prefix = "" if lang == "tj" else f"/{lang}"
    return f"{prefix}/city/{CITY_SLUGS[idx]}"


def build_aq_cities_section(lang, tr, current_idx):
    """Every city's current US AQI, grouped by region. app.js refreshes the numbers
    live and re-translates it in place, so it carries data-* hooks, not static-lang."""
    meta = "US AQI · Open-Meteo / EU Copernicus CAMS"
    if SNAPSHOT["time"]:
        meta += " · " + tt(tr, "aqCities.updated", time=snapshot_time_str())

    groups = []
    for region in REGION_ORDER:
        cities = [c for c in CITIES_DATA if c["region"] == region]
        cities.sort(key=lambda c: get_city_name(tr, c["idx"]))
        rows = []
        for c in cities:
            idx = c["idx"]
            aq = SNAPSHOT["aq"].get(idx)
            aqi = aq["us_aqi"] if aq else None
            lvl = f"aq-l{aqi_idx(aqi)}" if aqi is not None else "aq-lx"
            status = _h(tt(tr, f"aqi.{aqi_idx(aqi)}.label")) if aqi is not None else ""
            current = ' aria-current="true"' if idx == current_idx else ""
            data_aqi = f' data-aqi="{aqi}"' if aqi is not None else ""
            rows.append(
                f'        <li><a class="aq-city" href="{city_href(lang, idx)}" data-city="{idx}"{data_aqi}{current}>'
                f'<span class="aq-city-name">{_h(get_city_name(tr, idx))}</span>'
                f'<span class="aq-city-status">{status}</span>'
                f'<span class="aq-pill {lvl}">{aqi if aqi is not None else "—"}</span></a></li>'
            )
        groups.append(
            f'    <div class="aq-region">\n'
            f'      <h3 class="aq-region-name" data-i18n="region.{region}.full">{_h(tt(tr, f"region.{region}.full"))}</h3>\n'
            f'      <ul class="aq-city-list">\n' + "\n".join(rows) + "\n      </ul>\n    </div>"
        )

    ranges = ["0-50", "51-100", "101-150", "151-200", "201+"]
    legend = "".join(
        f'<span class="aq-l{i}"><i aria-hidden="true"></i><span data-i18n="aqi.{i}.label">{_h(tt(tr, f"aqi.{i}.label"))}</span> {r}</span>'
        for i, r in enumerate(ranges)
    )
    return (
        '<section class="aq-cities" id="aq-cities" aria-labelledby="aq-cities-title">\n'
        '  <div class="aq-cities-header">\n'
        f'    <h2 id="aq-cities-title" data-i18n="aqCities.title">{_h(tt(tr, "aqCities.title"))}</h2>\n'
        f'    <span class="aq-cities-meta" id="aq-cities-meta" data-time="{_h(snapshot_time_str())}">{_h(meta)}</span>\n'
        '  </div>\n'
        f'  <p class="aq-cities-hint" data-i18n="aqCities.hint">{_h(tt(tr, "aqCities.hint"))}</p>\n'
        '  <div class="aq-cities-grid">\n' + "\n".join(groups) + "\n  </div>\n"
        f'  <div class="aq-legend">{legend}</div>\n'
        '</section>'
    )


def pollen_year_levels(region):
    """Region-adjusted monthly intensity (0-4) per category: the strongest species wins."""
    mults = REGION_MULTIPLIERS[region]
    out = {}
    for cat in ("tree", "grass", "weed"):
        rows = [sp["months"] for sp in SEASONAL_DATA if sp["cat"] == cat]
        out[cat] = [min(4, round(max(r[m] for r in rows) * mults[cat])) for m in range(12)]
    return out


SEG_CLASSES = ["seg-none", "seg-low", "seg-mod", "seg-high", "seg-vhigh"]


def build_city_about_section(city_idx, lang, tr):
    """About-this-city card for city pages: today's reading, key facts, pollen year, neighbours."""
    city = CITIES_DATA[city_idx]
    region, elev = city["region"], city["elev"]
    name = get_city_name(tr, city_idx)
    region_name = tr.get(f"region.{region}.full", region)

    shift = compute_bloom_shift(elev)
    if shift == 0:
        bloom = tt(tr, "cityAbout.baseline")
    elif elev > 800:
        bloom = tt(tr, "cityAbout.later", n=shift)
    else:
        bloom = tt(tr, "cityAbout.earlier", n=shift)

    lead = aq_now_sentence(city_idx, lang, tr)
    lead_html = f'  <p class="city-about-lead">{_h(lead)}</p>\n' if lead else ""

    def fact(label_key, value):
        return (f'    <div class="city-fact"><div class="city-fact-label">{_h(tt(tr, label_key))}</div>'
                f'<div class="city-fact-val">{_h(value)}</div></div>')

    facts = "\n".join([fact("cityAbout.elev", f"{elev} m"), fact("cityAbout.region", region_name),
                       fact("cityAbout.bloom", bloom)])

    # Pollen year heat strip (ARIA table: each cell is announced as "Month: Level")
    months = [tr.get(f"month.{i}", "") for i in range(12)]
    labels = INTENSITY_LABELS[lang]
    now_m = (SNAPSHOT["time"] or datetime.datetime.now(datetime.timezone.utc) + TJ_UTC_OFFSET).month - 1
    head = ['    <div role="row" style="display:contents"><span role="columnheader"></span>']
    for m, mn in enumerate(months):
        cls = " now" if m == now_m else ""
        head.append(f'<span class="pollen-year-month{cls}" role="columnheader">{_h(mn)}</span>')
    head.append("</div>")
    rows = ["".join(head)]
    for cat, levels in pollen_year_levels(region).items():
        cells = [f'    <div role="row" style="display:contents"><span class="pollen-year-label" role="rowheader">{_h(tt(tr, "cityAbout." + cat))}</span>']
        for m, lv in enumerate(levels):
            cls = SEG_CLASSES[lv] + (" now" if m == now_m else "")
            cells.append(f'<span class="pollen-year-cell {cls}" role="cell" aria-label="{_h(months[m])}: {_h(labels[lv])}" title="{_h(months[m])}: {_h(labels[lv])}"></span>')
        cells.append("</div>")
        rows.append("".join(cells))
    legend = "".join(f'<span><i class="{SEG_CLASSES[i]}" aria-hidden="true"></i>{_h(labels[i])}</span>' for i in range(1, 5))

    # Neighbours in the same region, closest elevation first
    same = sorted((c for c in CITIES_DATA if c["region"] == region and c["idx"] != city_idx),
                  key=lambda c: abs(c["elev"] - elev))[:6]
    chips = "".join(f'<a class="city-chip" href="{city_href(lang, c["idx"])}">{_h(get_city_name(tr, c["idx"]))}</a>' for c in same)
    nearby = ""
    if chips:
        nearby = (f'  <h3>{_h(tt(tr, "cityAbout.nearby", region=region_name))}</h3>\n'
                  f'  <nav class="city-chips" aria-label="{_h(tt(tr, "cityAbout.nearby", region=region_name))}">{chips}</nav>\n')

    year_title = _h(tt(tr, "cityAbout.pollenYear", city=name))
    return (
        f'<section class="city-about" id="city-about" data-city="{city_idx}" data-static-lang="{lang}" aria-labelledby="city-about-title">\n'
        f'  <h2 id="city-about-title">{_h(CITY_SEO_HEADING[lang].format(city=name))}</h2>\n'
        f"{lead_html}"
        f'  <div class="city-facts">\n{facts}\n  </div>\n'
        f'  <h3>{year_title}</h3>\n'
        f'  <div class="pollen-year" role="table" aria-label="{year_title}">\n' + "\n".join(rows) + "\n  </div>\n"
        f'  <div class="pollen-year-legend">{legend}</div>\n'
        f"{nearby}"
        "</section>"
    )


def build_faq_section(lang):
    """FAQ for the Insights tab: same questions as the FAQPage JSON-LD, as an accordion."""
    tr = load_translations(lang)
    items = "\n".join(
        f'    <details class="faq-item"><summary><span>{_h(f["q"][lang])}</span><span class="icon">chevron_right</span></summary>'
        f'<div class="faq-answer">{_h(f["a"][lang])}</div></details>'
        for f in FAQ_DATA
    )
    return (
        f'<section class="faq" data-static-lang="{lang}" aria-labelledby="faq-title">\n'
        f'  <h2 class="section-title" id="faq-title">{_h(tt(tr, "faq.title"))}</h2>\n'
        f'  <div class="faq-list">\n{items}\n  </div>\n'
        "</section>"
    )


_ICON_SVG = None


def load_icon_svgs():
    """Read the ICON_SVG table from app.js (single source of truth for icon paths)."""
    src = open(os.path.join(SCRIPT_DIR, "app.js"), encoding="utf-8").read()
    block = src[src.index("var ICON_SVG = {"):]
    block = block[:block.index("\n};")]
    return dict(re.findall(r"^\s*(\w+):\s*'([^']*)'", block, flags=re.MULTILINE))


def inline_icons(html):
    """Replace <span class="icon">name</span> placeholders with inline SVG, exactly as
    the app.js sweep would, so crawlers and no-JS visitors never read icon names as text."""
    global _ICON_SVG
    if _ICON_SVG is None:
        _ICON_SVG = load_icon_svgs()

    def _svg(m):
        extra, attrs, name = m.group(1) or "", m.group(2) or "", m.group(3).strip()
        paths = _ICON_SVG.get(name)
        if paths is None:
            return m.group(0)
        return f'<svg class="icon{extra}"{attrs} viewBox="0 0 24 24" aria-hidden="true">{paths}</svg>'

    return re.sub(r'<span class="icon( filled)?"((?: [a-z-]+="[^"]*")*)>([a-z_]+)</span>', _svg, html)


def replace_nav_hrefs(html, lang):
    """Replace nav href attributes with correct language-prefixed paths."""
    prefix = "" if lang == "tj" else f"/{lang}"
    dash_path = prefix + "/" if prefix else "/"
    tab_map = {
        "/dashboard": dash_path,
        "/forecast": prefix + "/forecast",
        "/regions": prefix + "/regions",
        "/insights": prefix + "/insights",
    }
    for old_path, new_path in tab_map.items():
        html = html.replace(f'href="{old_path}"', f'href="{new_path}"')
    if prefix:
        html = html.replace(
            'href="/" class="nav-brand"',
            f'href="{dash_path}" class="nav-brand"',
        )
        html = html.replace(
            'href="/regions" id="dash-view-all"',
            f'href="{prefix}/regions" id="dash-view-all"',
        )
    return html


# ── Live data snapshot (baked into HTML so crawlers see real numbers) ──
#
# Google renders the page but the browser-side Open-Meteo calls don't complete
# in its renderer, so without this the indexed page says "air quality data
# unavailable". At build time we fetch the same keyless APIs the app uses and
# write the current readings into the initial HTML. app.js replaces them with
# live data on load, and keeps them if its own fetch fails.

AQ_CURRENT = ("pm2_5,pm10,ozone,nitrogen_dioxide,sulphur_dioxide,carbon_monoxide,us_aqi,"
              "us_aqi_pm2_5,us_aqi_pm10,us_aqi_ozone,us_aqi_nitrogen_dioxide,"
              "us_aqi_sulphur_dioxide,us_aqi_carbon_monoxide")
WX_CURRENT = "temperature_2m,relative_humidity_2m,wind_speed_10m,precipitation,weather_code,uv_index"
TJ_UTC_OFFSET = datetime.timedelta(hours=5)  # Tajikistan: UTC+5, no DST

SNAPSHOT = {"aq": {}, "wx": {}, "time": None}
_EN_TR = None


def read_city_coords(template_html):
    """Coordinates the app actually fetches with: the city-select option values."""
    coords = {}
    for m in re.finditer(r'<option value="([-\d.]+),([-\d.]+)" data-idx="(\d+)"', template_html):
        coords[int(m.group(3))] = (m.group(1), m.group(2))
    return coords


def _fetch_json(base, params, timeout=20, attempts=3):
    """GET JSON with retries (1s, 2s backoff). Raises after the last attempt."""
    import time
    import urllib.parse
    import urllib.request
    url = base + "?" + urllib.parse.urlencode(params)
    req = urllib.request.Request(url, headers={"User-Agent": "AllergyTJ-build"})
    for n in range(attempts):
        try:
            with urllib.request.urlopen(req, timeout=timeout) as res:
                return json.loads(res.read().decode("utf-8"))
        except Exception:
            if n == attempts - 1:
                raise
            time.sleep(2 ** n)


def _is_num(v):
    return isinstance(v, (int, float)) and not isinstance(v, bool) and v == v and abs(v) < 1e6


def _clean(cur, keys):
    """Third-party data is untrusted: keep only the fields we render, and only real numbers."""
    return {k: cur[k] for k in keys if _is_num(cur.get(k))}


AQ_KEYS = AQ_CURRENT.split(",")
WX_KEYS = WX_CURRENT.split(",")


def fetch_snapshot(coords):
    """One multi-location request per API for all cities. Never raises."""
    if os.environ.get("SKIP_LIVE_DATA"):
        print("  Live data: skipped (SKIP_LIVE_DATA set)")
        return
    idxs = sorted(coords)
    lats = ",".join(coords[i][0] for i in idxs)
    lngs = ",".join(coords[i][1] for i in idxs)

    def _locations(data):
        data = data if isinstance(data, list) else [data]
        if len(data) != len(idxs):  # a partial answer can't be mapped back to cities safely
            raise ValueError(f"expected {len(idxs)} locations, got {len(data)}")
        return zip(idxs, (d if isinstance(d, dict) else {} for d in data))

    try:
        data = _fetch_json("https://air-quality-api.open-meteo.com/v1/air-quality",
                           {"latitude": lats, "longitude": lngs, "current": AQ_CURRENT, "timezone": "auto"})
        for i, loc in _locations(data):
            cur = _clean(loc.get("current") or {}, AQ_KEYS)
            if "us_aqi" in cur and 0 <= cur["us_aqi"] <= 999:
                cur["us_aqi"] = int(round(cur["us_aqi"]))
                SNAPSHOT["aq"][i] = cur
    except Exception as e:  # network/API failure must never break the deploy
        print(f"  Live data: air quality unavailable ({type(e).__name__}); pages keep their placeholders")

    try:
        data = _fetch_json("https://api.open-meteo.com/v1/forecast",
                           {"latitude": lats, "longitude": lngs, "current": WX_CURRENT,
                            "daily": "precipitation_sum", "forecast_days": "1", "timezone": "auto"})
        for i, loc in _locations(data):
            cur = _clean(loc.get("current") or {}, WX_KEYS)
            if "temperature_2m" in cur:
                cur["weather_code"] = int(cur.get("weather_code", 0))
                precip = ((loc.get("daily") or {}).get("precipitation_sum") or [None])[0]
                if _is_num(precip):
                    cur["precip_today"] = precip
                SNAPSHOT["wx"][i] = cur
    except Exception as e:
        print(f"  Live data: weather unavailable ({type(e).__name__}); pages keep their placeholders")

    if SNAPSHOT["aq"] or SNAPSHOT["wx"]:
        SNAPSHOT["time"] = datetime.datetime.now(datetime.timezone.utc) + TJ_UTC_OFFSET
    print(f"  Live data: AQI for {len(SNAPSHOT['aq'])} cities, weather for {len(SNAPSHOT['wx'])} cities")


def tt(tr, key, **params):
    """Python twin of app.js t(): current language, then English, then the key."""
    global _EN_TR
    if _EN_TR is None:
        _EN_TR = load_translations("en")
    s = tr.get(key) or _EN_TR.get(key) or key
    for k, v in params.items():
        s = s.replace("{" + k + "}", str(v))
    return s


def snapshot_time_str():
    return SNAPSHOT["time"].strftime("%d.%m.%Y %H:%M") if SNAPSHOT["time"] else ""


AQI_COLORS = ["#1b5e20", "#8c6d00", "#bf360c", "#b71c1c", "#4a148c"]


def aqi_idx(aqi):
    return 0 if aqi <= 50 else 1 if aqi <= 100 else 2 if aqi <= 150 else 3 if aqi <= 200 else 4


def _icon(name):
    # Static icon spans are swapped for inline SVGs by app.js on load
    return f'<span class="icon">{name}</span>'


def aq_pollutants(cur):
    """Pollutants sorted by sub-AQI, highest first (same order as renderAqi)."""
    pols = [
        ("o3", cur.get("ozone"), cur.get("us_aqi_ozone")),
        ("pm25", cur.get("pm2_5"), cur.get("us_aqi_pm2_5")),
        ("pm10", cur.get("pm10"), cur.get("us_aqi_pm10")),
        ("no2", cur.get("nitrogen_dioxide"), cur.get("us_aqi_nitrogen_dioxide")),
        ("so2", cur.get("sulphur_dioxide"), cur.get("us_aqi_sulphur_dioxide")),
        ("co", cur.get("carbon_monoxide"), cur.get("us_aqi_carbon_monoxide")),
    ]
    return sorted(pols, key=lambda p: (p[2] is None, -(p[2] or 0)))


def snapshot_attrs(city_idx, data):
    """data-* attributes app.js reads to re-render the snapshot (in any language) if its
    live fetch fails. The JSON sits in a quoted attribute, so quotes must be escaped."""
    blob = html_mod.escape(json.dumps(data, separators=(",", ":")), quote=True)
    return (f'data-baked-city="{city_idx}" data-snapshot="{blob}" '
            f'data-snapshot-time="{_h(snapshot_time_str())}"')


def render_aqi_card_inner(cur, tr):
    """Static port of renderAqi() in app.js (same markup and classes)."""
    aqi = cur["us_aqi"]
    idx = aqi_idx(aqi)
    color = AQI_COLORS[idx]
    pols = aq_pollutants(cur)
    dominant = pols[0] if pols and pols[0][2] is not None else None

    rows = []
    for key, val, sub in pols:
        val_str = f"{round(val, 1)} µg/m³" if val is not None else "—"
        sub_color = AQI_COLORS[aqi_idx(sub)] if sub is not None else "var(--muted)"
        bar = min(sub / 150 * 100, 100) if sub is not None else 0
        dom_cls = " aqi-dom" if dominant and key == dominant[0] else ""
        rows.append(
            f'<div class="aqi-row{dom_cls}"><span class="pol-name">{_h(tt(tr, "aqi.pol." + key))}</span>'
            f'<span class="pol-val">{val_str}</span>'
            f'<span class="pol-sub" style="color:{sub_color}">{sub if sub is not None else "—"}</span>'
            f'<span class="pol-bar"><span class="pol-bar-fill" style="width:{bar:.0f}%;background:{sub_color}"></span></span></div>'
        )

    pm25 = cur.get("pm2_5")
    who = ""
    if pm25 is not None:
        if pm25 < 5:
            who = f'<div class="aqi-who-badge aqi-who-ok">{_icon("check_circle")} {_h(tt(tr, "aqi.who.withinGuideline"))}</div>'
        elif pm25 >= 15:
            x = round(pm25 / 15 * 10) / 10
            who = f'<div class="aqi-who-badge">{_icon("alert_triangle")} {_h(tt(tr, "aqi.who.above24h", x=x))}</div>'
        else:
            who = f'<div class="aqi-who-badge aqi-who-caution">{_icon("info")} {_h(tt(tr, "aqi.who.aboveAnnual"))}</div>'

    health = ""
    gkey = f"aqi.health.{idx}.general"
    if tt(tr, gkey) != gkey:
        health = f'<div class="aqi-health-context aqi-health-tier-{idx}"><div class="aqi-health-general">{_h(tt(tr, gkey))}</div>'
        vkey = f"aqi.health.{idx}.vulnerable"
        if tt(tr, vkey) != vkey:
            health += f'<div class="aqi-health-vulnerable">{_icon("info")}<span>{_h(tt(tr, vkey))}</span></div>'
            acts = [tt(tr, f"aqi.health.{idx}.action{n}") for n in (1, 2, 3)]
            acts = [a for n, a in zip((1, 2, 3), acts) if a != f"aqi.health.{idx}.action{n}"]
            if acts:
                health += '<ul class="aqi-health-actions">' + "".join(f"<li>{_h(a)}</li>" for a in acts) + "</ul>"
        health += "</div>"

    dust = ""
    if dominant and dominant[0] == "pm10":
        dust = f'<div class="aqi-dust-note">{_icon("air")}<span>{_h(tt(tr, "aqi.dustNote"))}</span></div>'

    dom_html = ""
    if dominant:
        dom_html = (f'<div class="aqi-dominant-label">{_h(tt(tr, "aqi.dominant"))}: '
                    f'<strong>{_h(tt(tr, "aqi.pol." + dominant[0]))}</strong></div>')

    return (
        f'<div class="aqi-summary"><div class="aqi-circle" style="background:{color}">'
        f'<div class="aqi-num">{aqi}</div><div class="aqi-lbl">{_h(tt(tr, "aqi.usAqi"))}</div></div>'
        f'<div class="aqi-details"><div class="aqi-status" style="color:{color}">{_h(tt(tr, f"aqi.{idx}.label"))}</div>'
        f'<div class="aqi-desc" style="color:{color}">{_h(tt(tr, f"aqi.{idx}.desc"))}</div>'
        f'{dom_html}{who}</div></div>'
        f'<div class="aqi-breakdown">{"".join(rows)}</div>'
        f'{health}{dust}'
        f'<div class="aqi-disclaimer">{_h(tt(tr, "aqi.disclaimer"))} '
        f'{_h(tt(tr, "aqi.snapshot", time=snapshot_time_str()))}</div>'
    )


def wx_icon_name(code):
    """Static port of wxIcon() in app.js."""
    if code >= 95: return "thunderstorm"
    if code >= 80: return "rainy_heavy"
    if code >= 71: return "weather_snowy"
    if code >= 61: return "rainy"
    if code >= 51: return "rainy_light"
    if code >= 45: return "foggy"
    if code == 3: return "cloud"
    if code in (1, 2): return "partly_cloudy_day"
    return "wb_sunny"


def uv_color(val):
    if val is None: return "var(--muted)"
    if val >= 11: return "#7b2ff7"
    if val >= 8: return "#d32f2f"
    if val >= 6: return "#e65100"
    if val >= 3: return "#f9a825"
    return "#388e3c"


def render_wx_block(cur, tr, city_idx):
    """Static port of the weather hero in renderDashboard()."""
    code = cur.get("weather_code") or 0
    hum = cur.get("relative_humidity_2m") or 0
    hum_desc = tt(tr, "wx.dry") if hum < 35 else tt(tr, "wx.humid") if hum > 70 else tt(tr, "wx.comfortable")
    uv = cur.get("uv_index")
    uv_str = f"{uv:.1f}" if uv is not None else "—"
    precip = cur.get("precip_today")
    precip_str = f"{precip:.1f}" if precip is not None else "0.0"
    wx_key = f"wx.{code}"
    wx_desc = tt(tr, wx_key)
    if wx_desc == wx_key:  # untranslated WMO code: same "—" as wxDescription() in app.js
        wx_desc = "—"

    def stat(icon, val, label, style=""):
        return (f'<div class="dash-wx-stat"><div class="dash-wx-stat-icon">{_icon(icon)}</div>'
                f'<div class="dash-wx-stat-val"{style}>{val}</div>'
                f'<div class="dash-wx-stat-label">{_h(tt(tr, label))}</div></div>')

    return (
        f'<div class="dash-wx" id="dash-wx" {snapshot_attrs(city_idx, cur)}>\n'
        f'    <div class="dash-wx-hero">\n'
        f'      <div class="dash-wx-icon" id="dash-wx-icon">{_icon(wx_icon_name(code))}</div>\n'
        f'      <div class="dash-wx-temp" id="dash-wx-temp">{round(cur["temperature_2m"])}°<span class="unit">C</span></div>\n'
        f'      <div class="dash-wx-condition">\n'
        f'        <div class="dash-wx-now" id="dash-wx-now">{_h(wx_desc)}</div>\n'
        f'        <div class="dash-wx-desc" id="dash-wx-desc">{_h(hum_desc)}</div>\n'
        f'      </div>\n'
        f'    </div>\n'
        f'    <div class="dash-wx-stats" id="dash-wx-stats">'
        + stat("humidity_percentage", f"{round(hum)}%", "wx.label.humidity")
        + stat("air", f"{round(cur.get('wind_speed_10m') or 0)} km/h", "wx.label.wind")
        + stat("wb_sunny", uv_str, "wx.label.uv", f' style="color:{uv_color(uv)}"')
        + stat("rainy", f"{precip_str} mm", "wx.label.rainToday")
        + '</div>\n  </div>'
    )


AQI_CARD_RE = re.compile(r'<div class="aqi-card" id="aqi-card"[^>]*>.*?(?=\n\s*<!-- Nearby Regions -->)', re.DOTALL)
WX_BLOCK_RE = re.compile(r'<div class="dash-wx" id="dash-wx"[^>]*>.*?(?=\n\s*<!-- Allergen Profile -->)', re.DOTALL)
_TEMPLATE_BLOCKS = {}


def bake_live_data(html, city_idx, tr):
    """Write the snapshot for one city into the dashboard's AQI card and weather hero.
    Without data for this city, restore the template's skeleton markup so a city page
    never inherits another city's numbers from the base page it was built from."""
    if not _TEMPLATE_BLOCKS:
        tpl = read_template()
        _TEMPLATE_BLOCKS["aq"] = AQI_CARD_RE.search(tpl).group(0)
        _TEMPLATE_BLOCKS["wx"] = WX_BLOCK_RE.search(tpl).group(0)

    cur = SNAPSHOT["aq"].get(city_idx)
    if cur:
        card = (f'<div class="aqi-card" id="aqi-card" {snapshot_attrs(city_idx, cur)}>'
                f'{render_aqi_card_inner(cur, tr)}</div>\n')
    else:
        card = _TEMPLATE_BLOCKS["aq"]
    html = AQI_CARD_RE.sub(lambda m: card, html, count=1)

    wx = SNAPSHOT["wx"].get(city_idx)
    block = render_wx_block(wx, tr, city_idx) + "\n" if wx else _TEMPLATE_BLOCKS["wx"]
    html = WX_BLOCK_RE.sub(lambda m: block, html, count=1)
    return html


def aq_now_sentence(city_idx, lang, tr):
    """Plain-text reading for a city, e.g. 'Air quality in Dushanbe now: US AQI 87 (Moderate). PM2.5 ...'"""
    cur = SNAPSHOT["aq"].get(city_idx)
    if not cur:
        return ""
    aqi = cur["us_aqi"]
    parts = [tt(tr, "seo.aqNow", city=get_city_name(tr, city_idx), aqi=aqi,
                label=tt(tr, f"aqi.{aqi_idx(aqi)}.label"))]
    if cur.get("pm2_5") is not None:
        parts.append(f"PM2.5: {round(cur['pm2_5'], 1)} µg/m³.")
    if cur.get("pm10") is not None:
        parts.append(f"PM10: {round(cur['pm10'], 1)} µg/m³.")
    dom = aq_pollutants(cur)[0]
    if dom[2] is not None:
        parts.append(f'{tt(tr, "aqi.dominant")}: {tt(tr, "aqi.pol." + dom[0])}.')
    parts.append(f"Open-Meteo / EU Copernicus CAMS, {snapshot_time_str()}.")
    return " ".join(parts)


def build_lang(lang):
    tr = load_translations(lang)
    html = read_template()
    html = transform_head(html, lang, tr)
    html = translate_body(html, tr)
    html = replace_h1_city_name(html, tr, 4)
    html = translate_options(html, tr, lang)
    html = replace_nav_hrefs(html, lang)
    html = fill_slot(html, "aq-cities", build_aq_cities_section(lang, tr, current_idx=4))
    html = fill_slot(html, "faq", build_faq_section(lang))
    html = bake_live_data(html, 4, tr)  # home dashboard defaults to Dushanbe
    html = inline_icons(html)
    # Language pill: mark this page's language active before JS runs
    html = html.replace('<button class="lang-btn active" data-lang=', '<button class="lang-btn" data-lang=')
    html = html.replace(f'<button class="lang-btn" data-lang="{lang}">', f'<button class="lang-btn active" data-lang="{lang}">')
    return html


def write_output(lang, html):
    cfg = LANG_CONFIG[lang]
    out_path = os.path.join(DIST_DIR, cfg["out_path"])
    os.makedirs(os.path.dirname(out_path), exist_ok=True)
    with open(out_path, "w", encoding="utf-8") as f:
        f.write(html)
    return out_path


# ── Per-city landing pages ──

CITY_SLUGS = [
    "balkh", "bokhtar", "buston", "danghara", "dushanbe",
    "farkhor", "ghafurov", "guliston", "hamadoni", "hisor",
    "isfara", "ishkashim", "istaravshan", "khorog", "khujand",
    "konibodom", "kulob", "murghab", "norak", "obigarm",
    "panjakent", "rasht", "roghun", "shahritus", "spitamen",
    "tursunzoda", "vahdat", "vakhsh", "vose", "yovon",
]

REGION_MULTIPLIERS = {
    "drs":     {"tree": 1.0, "grass": 1.0, "weed": 1.0},
    "khatlon": {"tree": 0.8, "grass": 1.3, "weed": 1.1},
    "sughd":   {"tree": 1.0, "grass": 1.1, "weed": 0.9},
    "gbao":    {"tree": 0.3, "grass": 0.3, "weed": 0.4},
    "valleys": {"tree": 0.8, "grass": 0.7, "weed": 0.9},
}

CITY_SEO_TITLE = {
    "en": "Allergy in {city} Today — Pollen Forecast & AQI — AllergyTJ",
    "ru": "Аллергия в {city} сегодня — пыльца и качество воздуха — AllergyTJ",
    "tj": "Аллергия дар {city} имрӯз — гардолуд ва сифати ҳаво — AllergyTJ",
}

CITY_SEO_DESC = {
    "en": "Live pollen risk and air quality in {city}, Tajikistan. Check today's allergen levels, 5-day forecast, and US AQI before going outside. {region}, {elev} m.",
    "ru": "Уровень пыльцы и качество воздуха в {city} сейчас. Прогноз аллергенов на 5 дней, индекс AQI — проверьте перед выходом. {region}, {elev} м.",
    "tj": "Сатҳи гардолуд ва сифати ҳаво дар {city} ҳозир. Пешгӯии аллергенҳо барои 5 рӯз, индекси AQI — пеш аз баромадан санҷед. {region}, {elev} м.",
}

CITY_SEO_HEADING = {
    "en": "Pollen Risk & Air Quality in {city}",
    "ru": "Риск пыльцы и качество воздуха: {city}",
    "tj": "Хатари гардолуд ва сифати ҳаво: {city}",
}



def get_city_name(tr, city_idx):
    """Get short city name (without region suffix)."""
    full = tr.get(f"city.{city_idx}", CITY_SLUGS[city_idx].title())
    return full.split(",")[0].strip()


def compute_bloom_shift(elev):
    """Hopkins' Bioclimatic Law: ~2 days per 100m from Dushanbe (800m)."""
    return round(abs(elev - 800) / 100 * 2)



def select_city_in_dropdown(html, city_idx):
    """Move the 'selected' attribute to the option with matching data-idx."""
    html = html.replace(" selected>", ">", 1)
    def _add_selected(m):
        if f'data-idx="{city_idx}"' in m.group(0):
            return m.group(0).replace("<option ", "<option selected ", 1)
        return m.group(0)
    return re.sub(r'<option [^>]*>[^<]*</option>', _add_selected, html)


def build_city_jsonld(city_idx, lang, tr):
    """Build city-specific JSON-LD (Place + WebPage) for AI answer engines."""
    city = CITIES_DATA[city_idx]
    slug = CITY_SLUGS[city_idx]
    city_name = get_city_name(tr, city_idx)
    region_name = tr.get(f"region.{city['region']}.full", city["region"])
    prefix = "" if lang == "tj" else f"/{lang}"
    url = f"{SITE_BASE}{prefix}/city/{slug}"

    ld = {
        "@context": "https://schema.org",
        "@type": "WebPage",
        "name": CITY_SEO_TITLE[lang].format(city=city_name),
        "url": url,
        "description": CITY_SEO_DESC[lang].format(
            city=city_name, region=region_name, elev=city["elev"],
        ),
        "about": {
            "@type": "Place",
            "name": city_name,
            "containedInPlace": {
                "@type": "AdministrativeArea",
                "name": f"{region_name}, Tajikistan",
            },
            "geo": {
                "@type": "GeoCoordinates",
                "latitude": city["lat"],
                "longitude": city["lng"],
                "elevation": city["elev"],
            },
        },
        "mainEntity": {
            "@type": "Dataset",
            "name": f"Pollen Risk & Air Quality Data — {city_name}",
            "description": f"Seasonal pollen calendar and real-time air quality tracking for {city_name}, Tajikistan",
            "spatialCoverage": {"@type": "Place", "name": f"{city_name}, Tajikistan"},
        },
    }
    return f'<script type="application/ld+json">\n{json.dumps(ld, ensure_ascii=False, indent=2)}\n</script>'


def city_page_url(lang, slug):
    """Build the canonical URL for a city page."""
    prefix = "" if lang == "tj" else f"/{lang}"
    return f"{SITE_BASE}{prefix}/city/{slug}"


def build_city_page(lang, city_idx, base_html, tr):
    """Generate a city-specific HTML page from the pre-built base."""
    city = CITIES_DATA[city_idx]
    slug = CITY_SLUGS[city_idx]
    city_name = get_city_name(tr, city_idx)
    region_name = tr.get(f"region.{city['region']}.full", city["region"])

    html = base_html

    title = CITY_SEO_TITLE[lang].format(city=city_name)
    html = re.sub(r"<title>[^<]*</title>", f"<title>{_h(title)}</title>", html)

    desc = CITY_SEO_DESC[lang].format(
        city=city_name, region=region_name, elev=city["elev"],
    )
    html = replace_meta_by_id(html, "meta-desc", desc)

    og_title = CITY_SEO_TITLE[lang].format(city=city_name)
    html = replace_meta_by_id(html, "og-title", og_title)
    html = replace_meta_by_id(html, "og-desc", desc)
    html = replace_meta_by_id(html, "og-image-alt", og_title)
    html = replace_meta_by_id(html, "twitter-title", og_title)
    html = replace_meta_by_id(html, "twitter-desc", desc)

    canonical = city_page_url(lang, slug)
    html = re.sub(
        r'(<link\s+rel="canonical"\s+href=")[^"]*(")',
        lambda m: m.group(1) + canonical + m.group(2),
        html,
    )
    html = replace_meta(html, 'property="og:url"', canonical)

    # Fix hreflang to point to city page equivalents in other languages
    tj_city_url = city_page_url("tj", slug)
    en_city_url = city_page_url("en", slug)
    ru_city_url = city_page_url("ru", slug)
    html = re.sub(
        r'(<link\s+rel="alternate"\s+hreflang="en"\s+href=")[^"]*(")',
        lambda m: m.group(1) + en_city_url + m.group(2), html,
    )
    html = re.sub(
        r'(<link\s+rel="alternate"\s+hreflang="ru"\s+href=")[^"]*(")',
        lambda m: m.group(1) + ru_city_url + m.group(2), html,
    )
    html = re.sub(
        r'(<link\s+rel="alternate"\s+hreflang="tg"\s+href=")[^"]*(")',
        lambda m: m.group(1) + tj_city_url + m.group(2), html,
    )
    html = re.sub(
        r'(<link\s+rel="alternate"\s+hreflang="x-default"\s+href=")[^"]*(")',
        lambda m: m.group(1) + tj_city_url + m.group(2), html,
    )

    # Fix geo meta tags to reflect this city's coordinates
    lat = city["lat"]
    lng = city["lng"]
    html = re.sub(
        r'(<meta\s+name="geo\.placename"\s+content=")[^"]*(")',
        lambda m: m.group(1) + _h(city_name) + m.group(2), html,
    )
    html = re.sub(
        r'(<meta\s+name="geo\.position"\s+content=")[^"]*(")',
        lambda m: m.group(1) + f"{lat};{lng}" + m.group(2), html,
    )
    html = re.sub(
        r'(<meta\s+name="ICBM"\s+content=")[^"]*(")',
        lambda m: m.group(1) + f"{lat}, {lng}" + m.group(2), html,
    )

    html = select_city_in_dropdown(html, city_idx)
    html = replace_h1_city_name(html, tr, city_idx)
    html = bake_live_data(html, city_idx, tr)

    html = fill_slot(html, "city-about", build_city_about_section(city_idx, lang, tr))
    html = fill_slot(html, "aq-cities", build_aq_cities_section(lang, tr, current_idx=city_idx))
    html = inline_icons(html)

    # Inject city-specific JSON-LD before closing </head>
    city_ld = build_city_jsonld(city_idx, lang, tr)
    html = html.replace("</head>", city_ld + "\n</head>", 1)

    return html


def write_city_page(lang, city_idx, html):
    """Write a city page HTML file to dist/."""
    slug = CITY_SLUGS[city_idx]
    prefix = "" if lang == "tj" else f"{lang}/"
    out_path = os.path.join(DIST_DIR, prefix, "city", slug, "index.html")
    os.makedirs(os.path.dirname(out_path), exist_ok=True)
    with open(out_path, "w", encoding="utf-8") as f:
        f.write(html)
    return out_path


# ── Sitemap generation ──

def build_sitemap():
    """Generate sitemap.xml with home pages, tab pages, and city pages."""
    today = datetime.date.today().isoformat()
    lines = [
        '<?xml version="1.0" encoding="UTF-8"?>',
        '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9"',
        '        xmlns:xhtml="http://www.w3.org/1999/xhtml">',
    ]

    def _hreflang_links(tj_path, en_path, ru_path):
        return [
            f'    <xhtml:link rel="alternate" hreflang="en" href="{SITE_BASE}{en_path}"/>',
            f'    <xhtml:link rel="alternate" hreflang="ru" href="{SITE_BASE}{ru_path}"/>',
            f'    <xhtml:link rel="alternate" hreflang="tg" href="{SITE_BASE}{tj_path}"/>',
            f'    <xhtml:link rel="alternate" hreflang="x-default" href="{SITE_BASE}{tj_path}"/>',
        ]

    def _url_entry(loc, tj_path, en_path, ru_path, priority, changefreq="daily"):
        entry = [f"  <url>", f"    <loc>{SITE_BASE}{loc}</loc>"]
        entry.extend(_hreflang_links(tj_path, en_path, ru_path))
        entry.extend([
            f"    <lastmod>{today}</lastmod>",
            f"    <changefreq>{changefreq}</changefreq>",
            f"    <priority>{priority}</priority>",
            "  </url>",
        ])
        return entry

    # Home pages
    for tj, en, ru, prio in [("/", "/en/", "/ru/", "1.0")]:
        lines.extend(_url_entry(tj, tj, en, ru, prio))
        lines.extend(_url_entry(en, tj, en, ru, prio))
        lines.extend(_url_entry(ru, tj, en, ru, prio))

    # Tab pages
    for tab, prio, freq in [("forecast", "0.8", "daily"), ("regions", "0.8", "daily"), ("insights", "0.7", "weekly")]:
        tj_p, en_p, ru_p = f"/{tab}", f"/en/{tab}", f"/ru/{tab}"
        lines.extend(_url_entry(tj_p, tj_p, en_p, ru_p, prio, freq))
        lines.extend(_url_entry(en_p, tj_p, en_p, ru_p, prio, freq))
        lines.extend(_url_entry(ru_p, tj_p, en_p, ru_p, prio, freq))

    # City pages
    for slug in CITY_SLUGS:
        tj_p = f"/city/{slug}"
        en_p = f"/en/city/{slug}"
        ru_p = f"/ru/city/{slug}"
        lines.extend(_url_entry(tj_p, tj_p, en_p, ru_p, "0.7"))
        lines.extend(_url_entry(en_p, tj_p, en_p, ru_p, "0.7"))
        lines.extend(_url_entry(ru_p, tj_p, en_p, ru_p, "0.7"))

    lines.append("</urlset>")
    return "\n".join(lines) + "\n"


# ── Static asset copying ──

COPY_FILES = [
    "app.js",
    "sw.js",
    "manifest.json",
    "robots.txt",
    "og-image.png",
    "og-image.svg",
    "og-image-en.png",
    "og-image-en.svg",
    "og-image-ru.png",
    "og-image-ru.svg",
    "0ccf34b16984487ba5a20b7d31f84d7a.txt",
    "privacy.html",
    "privacy-en.html",
    "privacy-ru.html",
]

COPY_DIRS = [
    "icons",
    "lang",
]


def copy_static_assets():
    """Copy static assets into dist/ so it's a complete deployable directory."""
    copied = 0
    for fname in COPY_FILES:
        src = os.path.join(SCRIPT_DIR, fname)
        if os.path.exists(src):
            shutil.copy2(src, os.path.join(DIST_DIR, fname))
            copied += 1
    for dirname in COPY_DIRS:
        src = os.path.join(SCRIPT_DIR, dirname)
        dst = os.path.join(DIST_DIR, dirname)
        if os.path.isdir(src):
            if os.path.exists(dst):
                shutil.rmtree(dst)
            shutil.copytree(src, dst)
            copied += 1
    return copied


def main():
    print("build_html.py — Static HTML pre-generation")
    print(f"Output directory: {DIST_DIR}\n")

    fetch_snapshot(read_city_coords(read_template()))

    # Home pages (3 languages)
    base_pages = {}
    for lang in ["tj", "en", "ru"]:
        html = build_lang(lang)
        out_path = write_output(lang, html)
        rel_path = os.path.relpath(out_path, SCRIPT_DIR)
        print(f"  [{lang.upper()}] {rel_path}")
        base_pages[lang] = html

    # City pages (30 cities × 3 languages)
    # (live snapshot is fetched in main() before the home pages are built)
    city_count = 0
    for lang in ["tj", "en", "ru"]:
        tr = load_translations(lang)
        for idx in range(len(CITIES_DATA)):
            city_html = build_city_page(lang, idx, base_pages[lang], tr)
            write_city_page(lang, idx, city_html)
            city_count += 1
    print(f"  Generated {city_count} city pages")

    # Sitemap
    sitemap = build_sitemap()
    sitemap_path = os.path.join(DIST_DIR, "sitemap.xml")
    with open(sitemap_path, "w", encoding="utf-8") as f:
        f.write(sitemap)
    print(f"  Generated sitemap.xml ({len(CITY_SLUGS) * 3 + 12} URLs)")

    n = copy_static_assets()
    print(f"  Copied {n} static assets to dist/")
    print("\nDone.")


if __name__ == "__main__":
    main()
