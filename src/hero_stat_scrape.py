# Pre-Req:
# - pip install playwright
# - playwright install

###################
##### IMPORTS #####
###################

from playwright.sync_api import sync_playwright
from playwright._impl._errors import TimeoutError as PlaywrightTimeoutError
from enum import StrEnum, IntEnum
from datetime import date
import os

#####################
##### CONSTANTS #####
#####################

class DictConstantEnum(StrEnum):
    ROLE = "Role"
    INPUT = "Input"
    GAME_MODE = "Game Mode"
    TIER = "Tier"
    MAP_NAME = "Map Name"
    REGION = "Region"
    WINRATE = "Win Rate"
    PICKRATE = "Pick Rate"

BASE_URL:str = "https://overwatch.blizzard.com/en-us/rates/"
WINRATE_VALUE:str = "winrate-value"
PICKRATE_VALUE:str = "pickrate-value"

# Roles

class RoleEnum(StrEnum):
    ALL = "All"
    TANK = "Tank"
    DAMAGE = "Damage"
    SUPPORT = "Support"

# Input

class InputEnum(StrEnum):
    PC = "PC"
    CONSOLE = "Console"

# Game Mode

class GameModeEnum(IntEnum):
    QUICK_PLAY_ROLE_QUEUE = 0
    COMPETITIVE_ROLE_QUEUE = 1

# Tier

class TierEnum(StrEnum):
    ALL = "All"
    BRONZE = "Bronze"
    SILVER = "Silver"
    GOLD = "Gold"
    PLATINUM = "Platinum"
    DIAMOND = "Diamond"
    MASTER = "Master"
    GRANDMASTER_AND_CHAMPION = "Grandmaster"

# Maps

ALL_MAPS:str = "all-maps"

class ClashMapEnum(StrEnum):
    HANAOKA = "hanaoka"
    THRONE_OF_ANUBIS = "throne-of-anubis"

class ControlMapEnum(StrEnum):
    # ANTARTIC_PENINSULA = "antarctic-peninsula"
    BUSAN = "busan"
    ILIOS = "ilios"
    LIJIANG_TOWER = "lijiang-tower"
    NEPAL = "nepal"
    OASIS = "oasis"
    SAMOA = "samoa"

class EscortMapEnum(StrEnum):
    CIRCUIT_ROYAL = "circuit-royal"
    DORADO = "dorado"
    HAVANA = "havana"
    JUNKERTOWN = "junkertown"
    RIALTO = "rialto"
    ROUTE_66 = "route-66"
    SHAMBALI_MONASTERY = "shambali-monastery"
    WATCHPOINT_GIBRALTAR = "watchpoint-gibraltar"

class FlashpointMapEnum(StrEnum):
    AATLIS = "aatlis"
    NEW_JUNK_CITY = "new-junk-city"
    SURAVASA = "suravasa"

class HybridMapEnum(StrEnum):
    BLIZZARD_WORLD = "blizzard-world"
    EICHENWALDE = "eichenwalde"
    HOLLYWOOD = "hollywood"
    KINGS_ROW = "kings-row"
    MIDTOWN = "midtown"
    NUMBANI = "numbani"
    PARAISO = "paraiso"

class PushMapEnum(StrEnum):
    COLOSSEO = "colosseo"
    ESPERANCA = "esperanca"
    NEW_QUEEN_STREET = "new-queen-street"
    RUNASAPI = "runasapi"

COMP_MAPS:tuple = (ControlMapEnum, EscortMapEnum, FlashpointMapEnum, HybridMapEnum, PushMapEnum)

# Region

class RegionEnum(StrEnum):
    AMERICAS = "Americas"
    ASIA = "Asia"
    EUROPE = "Europe"

# Heroes

ALL_HEROES:str = "all-heroes"

class TankHeroEnum(StrEnum):
    DVA = "dva"
    DOMINA = "domina"
    DOOMFIST = "doomfist"
    HAZARD = "hazard"
    JUNKER_QUEEN = "junker-queen"
    MAUGA = "mauga"
    ORISA = "orisa"
    RAMATTRA = "ramattra"
    REINHARDT = "reinhardt"
    ROADHOG = "roadhog"
    SIGMA = "sigma"
    WINSTON = "winston"
    WRECKING_BALL = "wrecking-ball"
    ZARYA = "zarya"

class DamageHeroEnum(StrEnum):
    ANRAN = "anran"
    ASHE = "ashe"
    BASTION = "bastion"
    CASSIDY = "cassidy"
    ECHO = "echo"
    EMRE = "emre"
    FREJA = "freja"
    GENJI = "genji"
    HANZO = "hanzo"
    JUNKRAT = "junkrat"
    MEI = "mei"
    PHARAH = "pharah"
    REAPER = "reaper"
    SOJOURN = "sojourn"
    SOLDIER_76 = "soldier-76"
    SOMBRA = "sombra"
    SYMMETRA = "symmetra"
    TORBJORN = "torbjorn"
    TRACER = "tracer"
    VENTURE = "venture"
    WIDOWMAKER = "widowmaker"

class SupportHeroEnum(StrEnum):
    ANA = "ana"
    BAPTISTE = "baptiste"
    BRIGITTE = "brigitte"
    ILLARI = "illari"
    JETPACK_CAT = "jetpack-cat"
    JUNO = "juno"
    KIRIKO = "kiriko"
    LIFEWEAVER = "lifeweaver"
    LUCIO = "lucio"
    MERCY = "mercy"
    MIZUKI = "mizuki"
    MOIRA = "moira"
    WUYANG = "wuyang"
    ZENYATTA = "zenyatta"

HERO_LIST:tuple = (
    *TankHeroEnum,
    *DamageHeroEnum,
    *SupportHeroEnum,
)

PLAYWRIGHT_TIMEOUT:int = 10000 # 10 Seconds

############################
##### GLOBAL VARIABLES #####
############################

# Global to prevent having to recreate browser
page = None

#############################
##### UTILITY FUNCTIONS #####
#############################

def convert_str_enum_to_title(target_enum):
    '''
    PyDoc
    '''
    return target_enum.replace("-", " ").title()

def get_hero_role(target_hero:str):
    '''
    Returns the role of the hero.
    If hero doesn't exist, will return All,
    most likely due to new character.
    '''
    target_role:str = RoleEnum.ALL
    if any(target_hero == h.value for h in TankHeroEnum):
        target_role = RoleEnum.TANK
    elif any(target_hero == h.value for h in DamageHeroEnum):
        target_role = RoleEnum.DAMAGE
    elif any(target_hero == h.value for h in SupportHeroEnum):
        target_role = RoleEnum.SUPPORT
    return target_role

def format_hero_csv(target_list:list) -> str:
    '''
    Returns CSV content as a string for hero tier/map stats
    '''
    csv_content = "Tier,Map,Win Rate,Pick Rate\n"
    for item in target_list:
        csv_content += f"{item[0]},{item[1]},{item[2]},{item[3]}\n"
    return csv_content

def get_csv_filename(
        target_hero:str, target_input:str,
        target_region:str) -> str:
    '''
    Generates a filename for the CSV with date prefix
    '''
    today:str = date.today().isoformat()
    target_hero_str:str = convert_str_enum_to_title(target_hero)
    target_input_str:str = convert_str_enum_to_title(target_input)
    target_region_str:str = convert_str_enum_to_title(target_region)
    return f"{today}-{target_input_str}-{target_region_str}-{target_hero_str}-info.csv"

##########################
##### MAIN FUNCTIONS #####
##########################

def pull_bulk_win_and_pick_rates(
        target_role:str, target_input:str, target_game_mode:str,
        target_map:str, target_region:str, target_hero:str,
        target_tier:str=TierEnum.ALL) -> float:
    '''
    Uses global page so page can be created outside of loops.
    Saves time by not having to create browser every time.
    Returns a winrate as float.
    '''
    global page
    url:str = f"{BASE_URL}?input={target_input}&map={target_map}&region={target_region}&role={target_role}&rq={target_game_mode}&tier={target_tier}"
    page.goto(url)
    try:
        page.wait_for_selector(f"#{target_hero}-{WINRATE_VALUE}", timeout=PLAYWRIGHT_TIMEOUT)
    except PlaywrightTimeoutError:
        print("Warning: Timeout waiting for element, proceeding anyway...")
    # Win Rate
    winrate_element = page.query_selector(f"#{target_hero}-{WINRATE_VALUE}")
    if not winrate_element:
        raise ValueError(f"Could not find winrate element for hero {target_hero}")
    winrate_str = winrate_element.inner_text()
    try:
        winrate = float(winrate_str.replace("%", ""))
    except ValueError:
        raise ValueError(f"Could not parse winrate '{winrate_str}' as float")
    # Pick Rate
    pickrate_element = page.query_selector(f"#{target_hero}-{PICKRATE_VALUE}")
    if not pickrate_element:
        raise ValueError(f"Could not find pickrate element for hero {target_hero}")
    pickrate_str = pickrate_element.inner_text()
    try:
        pickrate = float(pickrate_str.replace("%", ""))
    except ValueError:
        raise ValueError(f"Could not parse pickrate '{pickrate_str}' as float")
    return winrate, pickrate

def pull_hero_rates_for_every_comp_map(
        target_hero:str, target_input:str, target_region:str,
        target_tier:str=TierEnum.ALL) -> dict:
    '''
    Grabs the winrate for a hero for every comp map.
    Stores the winrates into a dictionary.
    '''
    global page
    hero_map_rates:dict = {}
    # Clean Target Hero String
    target_hero_str:str = target_hero.replace("-", " ").title()
    # Get Maps
    all_comp_maps:list = [target_map
                          for map_enum_class in COMP_MAPS
                          for target_map in map_enum_class]
    # Select Role
    target_role:str = get_hero_role(target_hero)
    # Grab Info
    with sync_playwright() as p:
        browser = p.chromium.launch(headless=True)
        page = browser.new_page()
        for target_map in all_comp_maps:
            target_map_str:str = target_map.replace("-", " ").title()
            print(f"Getting {target_hero_str} Win Rate For {target_map_str}...")
            winrate, pickrate = pull_bulk_win_and_pick_rates(
                target_role=target_role,
                target_input=target_input,
                target_game_mode=GameModeEnum.COMPETITIVE_ROLE_QUEUE,
                target_map=target_map,
                target_region=target_region,
                target_tier=target_tier,
                target_hero=target_hero,
            )
            hero_map_rates[target_map_str] = {
                DictConstantEnum.WINRATE: winrate,
                DictConstantEnum.PICKRATE: pickrate,
            }
        browser.close()
    return hero_map_rates

def pull_all_of_hero_rates_for_comp(
        target_hero:str, target_input:str, target_region:str) -> dict:
    '''
    PyDoc
    '''
    global page
    hero_rates:list = []
    # Clean Target Hero String
    target_hero_str:str = target_hero.replace("-", " ").title()
    # Get Maps
    all_comp_maps:list = [target_map
                          for map_enum_class in COMP_MAPS
                          for target_map in map_enum_class]
    # Select Role
    target_role:str = get_hero_role(target_hero)
    # Grab Info
    with sync_playwright() as p:
        browser = p.chromium.launch(headless=True)
        page = browser.new_page()
        for target_tier in TierEnum:
            if(target_tier == TierEnum.ALL):
                continue
            for target_map in all_comp_maps:
                target_map_str:str = target_map.replace("-", " ").title()
                print(f"Getting {target_hero_str} Win Rate For {target_map_str}...")
                winrate, pickrate = pull_bulk_win_and_pick_rates(
                    target_role=target_role,
                    target_input=target_input,
                    target_game_mode=GameModeEnum.COMPETITIVE_ROLE_QUEUE,
                    target_map=target_map,
                    target_region=target_region,
                    target_tier=target_tier,
                    target_hero=target_hero,
                )
                hero_rates.append(
                    (target_tier, target_map,
                     winrate, pickrate)
                )
    return hero_rates

def get_csv_for_hero(
        target_hero:str, target_input:str, target_region:str) -> tuple:
    '''
    Returns a tuple of (filename, csv_content) for the hero stats
    '''
    hero_rates:list = pull_all_of_hero_rates_for_comp(target_hero, target_input, target_region)
    csv_content = format_hero_csv(hero_rates)
    filename = get_csv_filename(target_hero, target_input, target_region)
    return filename, csv_content

def save_csv_for_hero(
        target_hero:str, target_input:str, target_region:str) -> None:
    '''
    Saves the CSV file to disk
    '''
    filename, csv_content = get_csv_for_hero(target_hero, target_input, target_region)
    with open(filename, "w") as csv_file:
        csv_file.write(csv_content)
    print(f"CSV saved: {filename}")

################
##### TEST #####
################

if __name__ == '__main__':
    default_hero = sorted([str(h) for h in HERO_LIST])[0]
    target_hero = os.getenv('TARGET_HERO', default_hero)
    target_input = os.getenv('TARGET_INPUT', str(InputEnum.PC))
    target_region = os.getenv('TARGET_REGION', str(RegionEnum.AMERICAS))
    
    # Log inputs received from environment (useful in CI runs)
    print('Inputs:')
    print(f"  TARGET_HERO={target_hero}")
    print(f"  TARGET_INPUT={target_input}")
    print(f"  TARGET_REGION={target_region}")
    
    save_csv_for_hero(
        target_hero=target_hero,
        target_input=target_input,
        target_region=target_region)