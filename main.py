from dataclasses import dataclass
import math
from drafter import *


set_website_title("Mountain Bike Setup Calculator")
set_website_style("terminal")

set_site_information(
    author="Lucas Mercurio",
    description="A calculator for estimated mountain bike tire "
                "and suspension settings.",
    sources="Simplified pressure calculations created for "
            "this project.",
    planning="Project brainstorming and design worksheets "
             "are included in the repository.",
    links=[]
)

set_website_framed(False)


@dataclass
class Tire:
    """Stores information about one bike tire."""
    position: str
    width: float
    wheel_size: float
    tubeless: bool
    recommended_psi: float = 0.0


@dataclass
class State:
    """Stores all information about the rider and bike."""
    rider_weight: float
    bike_weight: float
    gear_weight: float
    fork_travel: int
    rear_travel: int
    terrain_type: str
    has_rear_suspension: bool
    tires: list[Tire]
    fork_pressure: float = 0.0
    rear_pressure: float = 0.0


# Input validation helpers

def parse_number(value: str, allow_zero: bool = False):
    """Converts an input to a finite positive number.

    Returns None if the input is not a valid number or is outside
    the allowed range.
    """
    try:
        number = float(value)
    except (TypeError, ValueError):
        return None

    if not math.isfinite(number):
        return None

    if allow_zero:
        if number < 0:
            return None
    elif number <= 0:
        return None

    return number


def parse_positive_integer(value: str):
    """Converts an input to a positive whole number."""
    number = parse_number(value)

    if number is None or not number.is_integer():
        return None

    return int(number)


def calculate_total_weight(rider_weight: float,
                           bike_weight: float,
                           gear_weight: float) -> float:
    """Calculates the combined rider, bike, and gear weight."""
    return rider_weight + bike_weight + gear_weight


def calculate_tire_pressure(tire: Tire,
                            total_weight: float,
                            terrain: str) -> float:
    """Calculates an estimated starting tire pressure."""

    pressure = total_weight / 8.5

    if tire.position == "front":
        pressure = pressure * 0.95
    else:
        pressure = pressure * 1.05

    if tire.width <= 2.3:
        pressure = pressure + 1
    elif tire.width >= 2.5:
        pressure = pressure - 1

    if tire.wheel_size <= 26:
        pressure = pressure + 1
    elif tire.wheel_size < 29:
        pressure = pressure + 0.5

    if tire.tubeless:
        pressure = pressure - 1.5

    if terrain == "Rocky":
        pressure = pressure + 1.5
    elif terrain == "Muddy":
        pressure = pressure - 1

    return round(pressure, 1)


def calculate_fork_pressure(rider_weight: float) -> float:
    """Estimates starting front fork pressure."""
    return rider_weight * 0.5


def calculate_rear_pressure(rider_weight: float) -> float:
    """Estimates starting rear shock pressure."""
    return rider_weight * 1.1


def calculate_target_sag(travel: float,
                         percentage: float) -> float:
    """Calculates target suspension sag in millimeters."""
    return travel * percentage / 100


# Page content helpers

def bike_info_content(state: State, error: str = "") -> Page:
    """Builds the rider and bike information page."""
    content = [
        Header("Rider and Bike Information"),
        "Enter your weights in pounds.",
        "Rider weight:",
        "Your weight while wearing your riding clothes.",
        TextBox("rider_weight", state.rider_weight),
        "Bike weight:",
        "The weight of your bike, without you on it.",
        TextBox("bike_weight", state.bike_weight),
        "Gear weight:",
        "The weight of items you bring while riding, such as "
        "a helmet, water, tools, and a backpack.",
        TextBox("gear_weight", state.gear_weight),
        "Gear weight can be zero if you are not carrying extra gear.",
        " ",
        Button("Save and Continue", "save_bike_info"),
        Button("Back Home", "index")
    ]

    if error:
        content.insert(1, "Input error: " + error)

    return Page(state, content)


def suspension_content(state: State, error: str = "") -> Page:
    """Builds the suspension information page."""
    content = [
        Header("Suspension Information"),
        "Enter your suspension travel in millimeters (mm).",
        "Suspension travel is how far the suspension can compress.",
        "Front fork travel:",
        "The amount the front suspension can move when it absorbs "
        "bumps. You can usually find this in your bike specifications.",
        TextBox("fork_travel", state.fork_travel),
        "Does your bike have rear suspension?",
        "Choose no if your bike has a rigid frame with no rear shock.",
        CheckBox("has_rear_suspension",
                 state.has_rear_suspension),
        "Rear suspension travel:",
        "The amount the rear shock can compress. This only applies "
        "if your bike has rear suspension.",
        TextBox("rear_travel", state.rear_travel),
        "If your bike does not have rear suspension, "
        "the rear travel will be set to zero.",
        " ",
        Button("Save and Continue", "save_suspension"),
        Button("Back", "bike_info_page")
    ]

    if error:
        content.insert(1, "Input error: " + error)

    return Page(state, content)


def tire_setup_content(state: State, error: str = "") -> Page:
    """Builds the tire information and riding conditions page."""
    front_tire = state.tires[0]
    rear_tire = state.tires[1]

    content = [
        Header("Tire Information"),
        "Enter the information for each tire.",
        "Tire widths and wheel sizes should be in inches.",
        "Tire width is the width of the tire from side to side.",
        "Wheel size is the diameter of the wheel, commonly 26, "
        "27.5, or 29 inches.",
        " ",
        Header("Front Tire"),
        "Front tire width:",
        TextBox("front_width", front_tire.width),
        "Front wheel size:",
        TextBox("front_wheel_size", front_tire.wheel_size),
        "Front tire is tubeless:",
        "Tubeless tires do not use a separate inner tube.",
        CheckBox("front_tubeless", front_tire.tubeless),
        " ",
        Header("Rear Tire"),
        "Rear tire width:",
        TextBox("rear_width", rear_tire.width),
        "Rear wheel size:",
        TextBox("rear_wheel_size", rear_tire.wheel_size),
        "Rear tire is tubeless:",
        "Tubeless tires do not use a separate inner tube.",
        CheckBox("rear_tubeless", rear_tire.tubeless),
        " ",
        Header("Riding Conditions"),
        "Choose the terrain you ride most often:",
        "Smooth: mostly hard, even trails.",
        "Rocky: trails with lots of rocks and rough surfaces.",
        "Muddy: soft or wet trails.",
        "Mixed: a combination of different trail surfaces.",
        SelectBox(
            "terrain_type",
            ["Smooth", "Rocky", "Muddy", "Mixed"],
            state.terrain_type
        ),
        " ",
        Button("Save Tire Information", "save_tire_setup"),
        Button("Back", "suspension_page")
    ]

    if error:
        content.insert(1, "Input error: " + error)

    return Page(state, content)


# Website routes

@route
def index(state: State) -> Page:
    """Displays the home page and project introduction."""

    return Page(state, [
        Header("Mountain Bike Setup Calculator"),
        "Find estimated starting settings for your mountain bike.",
        " ",
        Header("How it works"),
        "1. Enter your rider and bike information.",
        "2. Enter your suspension information.",
        "3. Enter your tire information.",
        "4. View your recommended starting settings.",
        " ",
        "The calculator includes your riding gear in the total "
        "weight used for tire pressure calculations.",
        " ",
        "Not sure what a term means? Explanations are included "
        "throughout the setup pages.",
        " ",
        Button("Start Setup", "bike_info_page")
    ])


@route
def bike_info_page(state: State) -> Page:
    """Collects rider, bike, and gear weight."""
    return bike_info_content(state)


@route
def save_bike_info(state: State,
                   rider_weight: str,
                   bike_weight: str,
                   gear_weight: str) -> Page:
    """Validates and saves the rider, bike, and gear weights."""

    rider = parse_number(rider_weight)
    bike = parse_number(bike_weight)
    gear = parse_number(gear_weight, allow_zero=True)

    if rider is None:
        return bike_info_content(
            state,
            "Rider weight must be a number greater than zero."
        )

    if bike is None:
        return bike_info_content(
            state,
            "Bike weight must be a number greater than zero."
        )

    if gear is None:
        return bike_info_content(
            state,
            "Gear weight must be zero or a positive number."
        )

    state.rider_weight = rider
    state.bike_weight = bike
    state.gear_weight = gear

    return suspension_page(state)


@route
def suspension_page(state: State) -> Page:
    """Collects suspension information."""
    return suspension_content(state)


@route
def save_suspension(state: State,
                    fork_travel: str,
                    rear_travel: str,
                    has_rear_suspension: bool) -> Page:
    """Validates and saves suspension information."""

    fork = parse_positive_integer(fork_travel)

    if fork is None:
        return suspension_content(
            state,
            "Front fork travel must be a positive whole number "
            "of millimeters."
        )

    if has_rear_suspension:
        rear = parse_positive_integer(rear_travel)

        if rear is None:
            return suspension_content(
                state,
                "Rear suspension travel must be a positive whole "
                "number of millimeters."
            )

        state.rear_travel = rear
    else:
        state.rear_travel = 0
        state.rear_pressure = 0.0

    state.fork_travel = fork
    state.has_rear_suspension = has_rear_suspension

    return tire_setup_page(state)


@route
def tire_setup_page(state: State) -> Page:
    """Collects information about both tires."""
    return tire_setup_content(state)


@route
def save_tire_setup(state: State,
                    front_width: str,
                    front_wheel_size: str,
                    front_tubeless: bool,
                    rear_width: str,
                    rear_wheel_size: str,
                    rear_tubeless: bool,
                    terrain_type: str) -> Page:
    """Validates and saves tire information and riding conditions."""

    front_tire_width = parse_number(front_width)
    front_size = parse_number(front_wheel_size)
    rear_tire_width = parse_number(rear_width)
    rear_size = parse_number(rear_wheel_size)

    if front_tire_width is None:
        return tire_setup_content(
            state,
            "Front tire width must be a number greater than zero."
        )

    if front_size is None:
        return tire_setup_content(
            state,
            "Front wheel size must be a number greater than zero."
        )

    if rear_tire_width is None:
        return tire_setup_content(
            state,
            "Rear tire width must be a number greater than zero."
        )

    if rear_size is None:
        return tire_setup_content(
            state,
            "Rear wheel size must be a number greater than zero."
        )

    if terrain_type not in ["Smooth", "Rocky", "Muddy", "Mixed"]:
        return tire_setup_content(
            state,
            "Please choose one of the listed terrain types."
        )

    state.terrain_type = terrain_type

    front_tire = Tire(
        position="front",
        width=front_tire_width,
        wheel_size=front_size,
        tubeless=front_tubeless
    )

    rear_tire = Tire(
        position="rear",
        width=rear_tire_width,
        wheel_size=rear_size,
        tubeless=rear_tubeless
    )

    state.tires = [front_tire, rear_tire]

    return Page(state, [
        Header("Information Saved"),
        "Your bike information has been saved.",
        "You can now calculate your estimated setup.",
        " ",
        Button("Calculate My Setup", "calculate_setup"),
        Button("Edit Tire Information", "tire_setup_page")
    ])


@route
def calculate_setup(state: State) -> Page:
    """Calculates and updates the entire bike setup."""

    total_weight = calculate_total_weight(
        state.rider_weight,
        state.bike_weight,
        state.gear_weight
    )

    for tire in state.tires:
        tire.recommended_psi = calculate_tire_pressure(
            tire, total_weight, state.terrain_type
        )

    state.fork_pressure = calculate_fork_pressure(
        state.rider_weight
    )

    if state.has_rear_suspension:
        state.rear_pressure = calculate_rear_pressure(
            state.rider_weight
        )
    else:
        state.rear_pressure = 0.0

    return results_page(state)


@route
def results_page(state: State) -> Page:
    """Displays the calculated tire and suspension settings."""

    total_weight = calculate_total_weight(
        state.rider_weight,
        state.bike_weight,
        state.gear_weight
    )

    front_tire = state.tires[0]
    rear_tire = state.tires[1]

    front_sag = calculate_target_sag(
        state.fork_travel, 20
    )

    content = [
        Header("Your Mountain Bike Setup"),
        Header("Weight Information"),
        "Rider weight: " + str(state.rider_weight) + " lbs",
        "Bike weight: " + str(state.bike_weight) + " lbs",
        "Gear weight: " + str(state.gear_weight) + " lbs",
        "Total weight: " + str(total_weight) + " lbs",
        " ",
        Header("Tire Recommendations"),
        "Front tire: " + str(front_tire.recommended_psi) + " PSI",
        "Rear tire: " + str(rear_tire.recommended_psi) + " PSI",
        "PSI means pounds per square inch. It is the unit used "
        "to measure tire pressure.",
        " ",
        "Front tire width: " + str(front_tire.width) + " inches",
        "Rear tire width: " + str(rear_tire.width) + " inches",
        "Terrain: " + state.terrain_type,
        " ",
        Header("Suspension Recommendations"),
        "Fork starting pressure: "
        + str(round(state.fork_pressure, 1)) + " PSI",
        "Target fork sag: 20%",
        "Target fork sag distance: "
        + str(round(front_sag, 1)) + " mm",
        "Sag is how much the suspension compresses when you sit "
        "on the bike in your normal riding position."
    ]

    if state.has_rear_suspension:
        rear_sag = calculate_target_sag(
            state.rear_travel, 30
        )

        content.extend([
            " ",
            "Rear shock starting pressure: "
            + str(round(state.rear_pressure, 1)) + " PSI",
            "Target rear sag: 30%",
            "Target rear sag distance: "
            + str(round(rear_sag, 1)) + " mm"
        ])
    else:
        content.append("This bike does not have rear suspension.")

    content.extend([
        " ",
        Header("Important"),
        "These are estimated starting settings, not exact "
        "manufacturer recommendations.",
        "Check your tire and suspension limits and measure "
        "your actual sag before riding.",
        " ",
        Button("Start Over", "index"),
        Button("Edit Bike Information", "bike_info_page")
    ])

    return Page(state, content)


# Tests

test_state = State(
    rider_weight=160.0,
    bike_weight=30.0,
    gear_weight=10.0,
    fork_travel=140,
    rear_travel=120,
    terrain_type="Rocky",
    has_rear_suspension=True,
    tires=[
        Tire("front", 2.4, 29, True),
        Tire("rear", 2.4, 29, True)
    ]
)

assert_equal(calculate_total_weight(160, 30, 10), 200)
assert_equal(calculate_fork_pressure(160), 80.0)
assert_equal(calculate_rear_pressure(160), 176.0)
assert_equal(calculate_target_sag(140, 20), 28.0)
assert_equal(calculate_target_sag(120, 30), 36.0)

assert_equal(
    calculate_tire_pressure(test_state.tires[0], 200, "Rocky"),
    22.4
)

assert_equal(
    calculate_tire_pressure(test_state.tires[1], 200, "Rocky"),
    24.7
)

assert_equal(parse_number("160"), 160.0)
assert_equal(parse_number("0", allow_zero=True), 0.0)
assert_equal(parse_number("-5"), None)
assert_equal(parse_number("not a number"), None)
assert_equal(parse_number("nan"), None)
assert_equal(parse_positive_integer("140"), 140)
assert_equal(parse_positive_integer("140.5"), None)
assert_equal(parse_positive_integer("abc"), None)

assert_has(
    index(test_state),
    Button("Start Setup", "bike_info_page")
)

assert_has(
    bike_info_page(test_state),
    TextBox("rider_weight", 160.0)
)

assert_has(
    suspension_page(test_state),
    TextBox("fork_travel", 140)
)

assert_has(
    tire_setup_page(test_state),
    TextBox("front_width", 2.4)
)

assert_has(
    results_page(test_state),
    "Your Mountain Bike Setup"
)

bike_test = State(
    160.0, 30.0, 10.0, 140, 120, "Rocky", True,
    [Tire("front", 2.4, 29, True),
     Tire("rear", 2.4, 29, True)]
)

assert_equal(
    save_bike_info(bike_test, "170", "32", "12").state.rider_weight,
    170.0
)

suspension_test = State(
    160.0, 30.0, 10.0, 140, 120, "Rocky", True,
    [Tire("front", 2.4, 29, True),
     Tire("rear", 2.4, 29, True)]
)

assert_equal(
    save_suspension(suspension_test, "150", "130", True).state.rear_travel,
    130
)

tire_test = State(
    160.0, 30.0, 10.0, 140, 120, "Rocky", True,
    [Tire("front", 2.4, 29, True),
     Tire("rear", 2.4, 29, True)]
)

assert_equal(
    save_tire_setup(
        tire_test, "2.5", "29", True, "2.4", "29", True, "Mixed"
    ).state.terrain_type,
    "Mixed"
)

calculation_test = State(
    160.0, 30.0, 10.0, 140, 120, "Rocky", True,
    [Tire("front", 2.4, 29, True),
     Tire("rear", 2.4, 29, True)]
)

assert_equal(
    calculate_setup(calculation_test).state.fork_pressure,
    80.0
)


start_server(State(
    rider_weight=160.0,
    bike_weight=30.0,
    gear_weight=10.0,
    fork_travel=140,
    rear_travel=120,
    terrain_type="Rocky",
    has_rear_suspension=True,
    tires=[
        Tire("front", 2.4, 29, True),
        Tire("rear", 2.4, 29, True)
    ]
))
