import csv
import io
import json
import urllib.request
import zipfile
from pathlib import Path

FOLDER = Path(__file__).resolve().parent

OUTPUT = FOLDER / "hala-data.js"


def download(url):
    print(f"Downloading {url}")

    request = urllib.request.Request(
        url,
        headers={"User-Agent": "HalaBirthChart/1.0"}
    )

    with urllib.request.urlopen(request, timeout=180) as response:
        return response.read()


def javascript_data(value):
    return json.dumps(
        value,
        ensure_ascii=False,
        separators=(",", ":")
    ).replace("<", "\\u003c")


# Astronomy calculations

astronomy_url = (
    "https://cdn.jsdelivr.net/npm/"
    "astronomy-engine@2.1.19/astronomy.browser.min.js"
)

astronomy = download(astronomy_url).decode("utf-8")


# Country names

country_url = (
    "https://download.geonames.org/"
    "export/dump/countryInfo.txt"
)

country_data = download(country_url).decode("utf-8")

countries = {}

for line in country_data.splitlines():
    if not line or line.startswith("#"):
        continue

    columns = line.split("\t")

    if len(columns) >= 5:
        countries[columns[0]] = columns[4]


# States, provinces and regions

region_url = (
    "https://download.geonames.org/"
    "export/dump/admin1CodesASCII.txt"
)

region_data = download(region_url).decode("utf-8")

regions = {}
region_names = {}

for line in region_data.splitlines():
    columns = line.split("\t")

    if len(columns) < 3:
        continue

    code = columns[0]
    name = columns[1]

    country_code, region_code = code.split(".", 1)

    country = countries.get(country_code, country_code)

    region_names[code] = name

    regions[code] = (
        f"{name} {columns[2]} "
        f"{country} {country_code} {region_code}"
    )


# Worldwide cities, towns and suburbs

city_url = (
    "https://download.geonames.org/"
    "export/dump/cities500.zip"
)

city_archive = download(city_url)

cities = []

with zipfile.ZipFile(io.BytesIO(city_archive)) as archive:

    with archive.open("cities500.txt") as file:

        reader = csv.reader(
            io.TextIOWrapper(file, encoding="utf-8"),
            delimiter="\t",
            quoting=csv.QUOTE_NONE
        )

        for row in reader:

            if len(row) < 19:
                continue

            try:
                name = row[1]
                ascii_name = row[2]
                alternate_names = row[3]

                latitude = float(row[4])
                longitude = float(row[5])

                country_code = row[8]
                region_code = row[10]

                population = int(row[14] or 0)
                timezone = row[17]

                if not timezone:
                    continue

                country = countries.get(
                    country_code,
                    country_code
                )

                region_key = (
                    f"{country_code}.{region_code}"
                )

                region = region_names.get(
                    region_key,
                    ""
                )

                if country_code == "US":
                    region = region_code

                label = ", ".join(
                    part for part in [
                        name,
                        region,
                        country
                    ]
                    if part
                )

                aliases = " ".join([
                    ascii_name,
                    alternate_names.replace(",", " "),
                    country_code,
                    region_code
                ])

                cities.append([
                    label,
                    latitude,
                    longitude,
                    timezone,
                    aliases,
                    region_key,
                    population
                ])

            except (ValueError, IndexError):
                continue


# Prioritize more populated locations

cities.sort(key=lambda city: city[6], reverse=True)

cities = [city[:6] for city in cities]


# Zodiac signs

signs = [
    "Aries",
    "Taurus",
    "Gemini",
    "Cancer",
    "Leo",
    "Virgo",
    "Libra",
    "Scorpio",
    "Sagittarius",
    "Capricorn",
    "Aquarius",
    "Pisces"
]


# Arabic lunar mansions

names = [
    "Ash-Sharatayn",
    "Al-Butayn",
    "Ath-Thurayya",
    "Ad-Dabaran",
    "Al-Haqa",
    "Al-Hana",
    "Adh-Dhira",
    "An-Nathra",
    "At-Tarf",
    "Al-Jabha",
    "Az-Zubra",
    "As-Sarfa",
    "Al-Awwa",
    "As-Simak",
    "Al-Ghafr",
    "Az-Zubana",
    "Al-Iklil",
    "Al-Qalb",
    "Ash-Shawla",
    "An-Naaim",
    "Al-Balda",
    "Sad adh-Dhabih",
    "Sad Bula",
    "Sad as-Suud",
    "Sad al-Akhbiya",
    "Al-Fargh al-Muqaddam",
    "Al-Fargh al-Muakhkhar",
    "Ar-Risha"
]

arabic = [
    "الشرطان",
    "البطين",
    "الثريا",
    "الدبران",
    "الهقعة",
    "الهنعة",
    "الذراع",
    "النثرة",
    "الطرف",
    "الجبهة",
    "الزبرة",
    "الصرفة",
    "العواء",
    "السماك",
    "الغفر",
    "الزبانا",
    "الإكليل",
    "القلب",
    "الشولة",
    "النعائم",
    "البلدة",
    "سعد الذابح",
    "سعد بلع",
    "سعد السعود",
    "سعد الأخبية",
    "الفرغ المقدم",
    "الفرغ المؤخر",
    "الرشاء"
]


# Modern reflective interpretations

notes = [
    "You may feel most alive when beginning something new. "
    "Your willingness to move first can inspire others.",

    "You tend to value patience and emotional security. "
    "You may prefer to build trust gradually.",

    "You may have a natural eye for beauty and potential. "
    "Creative expression can help you feel connected.",

    "You may pursue your goals with considerable determination. "
    "Learning when to change direction can be valuable.",

    "Your curiosity may lead you toward unusual questions. "
    "You enjoy discovering what others overlook.",

    "You may be particularly adaptable during periods of change. "
    "Conversation helps you understand your experiences.",

    "You may express affection through protection and practical help. "
    "Remember to make room for your own needs.",

    "You may be sensitive to the atmosphere around you. "
    "Quiet environments can help you recover.",

    "You tend to notice subtle changes in people's behavior. "
    "Your observations may shape how you build trust.",

    "You may feel comfortable taking responsibility. "
    "Recognition matters most when it feels earned.",

    "You may have a strong sense of pride and loyalty. "
    "You value people who show up consistently.",

    "You may recognize when a chapter of your life is ending. "
    "Letting go can create space for new experiences.",

    "You may express care through thoughtful attention. "
    "Small gestures often carry considerable meaning for you.",

    "You may have a strong sense of balance and fairness. "
    "You often look for solutions that respect everyone involved.",

    "You may prefer to process difficult experiences privately. "
    "Trust develops through honesty and consistency.",

    "You may be drawn to questions of justice and reciprocity. "
    "Relationships can teach you about personal boundaries.",

    "You may have a quiet intensity that others notice over time. "
    "You are often drawn to experiences with emotional depth.",

    "You may experience your emotions deeply. "
    "Vulnerability can become a source of connection.",

    "You may be especially determined when facing a challenge. "
    "Your instincts can help you navigate difficult situations.",

    "You may feel energized by exploration and unfamiliar ideas. "
    "Personal freedom can be an important emotional need.",

    "You may benefit from occasional solitude. "
    "Reflection helps you decide what deserves your attention.",

    "You may take commitments seriously. "
    "You often learn through persistence and responsibility.",

    "You may be capable of absorbing difficult experiences "
    "and finding practical ways to move forward.",

    "You may find fulfillment through friendship and community. "
    "Shared ambitions can bring out your optimism.",

    "You may have a rich private life and a strong imagination. "
    "You value having space to explore your thoughts.",

    "You may feel inspired by generosity and collaboration. "
    "Helping others can strengthen your sense of purpose.",

    "You may naturally reflect on endings and transitions. "
    "Your experiences can give you a thoughtful perspective.",

    "You may be compassionate and emotionally perceptive. "
    "Creativity can help you understand what you are feeling."
]


# Sun interpretations

sun_text = [
    "take initiative and trust your instincts",
    "build a stable life around the things you value",
    "explore different ideas and learn through conversation",
    "create meaningful emotional connections",
    "express yourself through creativity and generosity",
    "notice details and improve the things around you",
    "seek balance and understand different perspectives",
    "look beneath the surface and pursue emotional honesty",
    "explore unfamiliar experiences and question assumptions",
    "work steadily toward meaningful long-term goals",
    "think independently and challenge existing conventions",
    "understand the world through imagination and empathy"
]


# Moon interpretations

moon_text = [
    "the freedom to act on your feelings",
    "familiar routines and physical comfort",
    "a conversation that helps you organize your thoughts",
    "the company of someone who knows you deeply",
    "warmth, affection and genuine appreciation",
    "a sense of order and a manageable routine",
    "peaceful surroundings and mutual understanding",
    "privacy, loyalty and emotional honesty",
    "space to explore and regain perspective",
    "structure, independence and a sense of progress",
    "personal freedom and room to think",
    "quiet reflection, music and creative expression"
]


# Verify Oak Lawn is searchable

oak_lawn = [
    city for city in cities
    if city[0].startswith("Oak Lawn, IL,")
]

if not oak_lawn:
    raise RuntimeError(
        "Oak Lawn was not found in the city database."
    )


# Write the JavaScript file

data = {
    "cities": cities,
    "regions": regions,
    "signs": signs,
    "names": names,
    "arabic": arabic,
    "notes": notes,
    "sunText": sun_text,
    "moonText": moon_text
}

temp_file = OUTPUT.with_suffix(".tmp")

with temp_file.open("w", encoding="utf-8") as file:

    file.write(
        "/* Hala birth chart data\n"
        "Location data adapted from GeoNames.\n"
        "https://www.geonames.org/\n"
        "Licensed under CC BY 4.0\n"
        "https://creativecommons.org/licenses/by/4.0/\n"
        "Astronomy Engine by Don Cross, MIT License.\n"
        "*/\n\n"
    )

    file.write(astronomy)
    file.write("\n;\n\n")

    for variable, value in data.items():

        file.write(
            f"const {variable} = "
            f"{javascript_data(value)};\n\n"
        )

temp_file.replace(OUTPUT)

print()
print("Hala database successfully created.")
print(f"Cities: {len(cities):,}")
print(f"Regions: {len(regions):,}")
print(f"Lunar mansions: {len(names)}")
print(f"Oak Lawn: {oak_lawn[0][0]}")
print(f"Saved to: {OUTPUT}")