

import os
from pathlib import Path
import html
import requests
import gradio as gr

from discovery import find_places
from planner import create_itinerary


BASE_DIR = Path(__file__).resolve().parent
IMAGES_DIR = BASE_DIR / "images"


CSS = """
@import url('https://fonts.googleapis.com/css2?family=Open+Sans:wght@400;500;600;700;800&display=swap');

:root {
    --peach: #F4D9BF;
    --cream: #FFF9F1;
    --red: #C9483B;
    --burgundy: #71383E;
    --green: #28553F;
    --pink: #F9A7C1;
    --yellow: #F3D78B;
    --blue: #B8CEEB;
}

body, .gradio-container, button, input, textarea, select {
    font-family: 'Open Sans', sans-serif !important;
}

body, .gradio-container {
    background: #FAF8F5 !important;
}

.gradio-container {
    max-width: 1250px !important;
    margin: auto !important;
}

#homepage {
    background: var(--peach);
    padding: 30px;
    border-radius: 26px;
}

.sidequest-header {
    display: flex;
    justify-content: space-between;
    align-items: center;
    border-bottom: 1px solid var(--burgundy);
    padding-bottom: 24px;
    margin-bottom: 30px;
}

.sidequest-logo {
    color: var(--burgundy);
    font-size: 29px;
    font-weight: 800;
}

.sidequest-nav {
    color: var(--burgundy);
    font-size: 15px;
    letter-spacing: 1px;
}

.sidequest-hero {
    display: grid;
    grid-template-columns: 1fr 0.95fr 1fr;
    align-items: center;
    gap: 24px;
}

.hero-photo {
    height: 430px;
    width: 100%;
    object-fit: cover;
    border-radius: 14px;
}

.hero-center {
    text-align: center;
    padding: 12px;
}

.hero-eyebrow {
    color: var(--burgundy);
    font-size: 13px;
    font-weight: 700;
    letter-spacing: 1px;
}

.hero-center h1 {
    color: var(--burgundy);
    font-size: clamp(25px, 2.7vw, 39px);
    line-height: 1.3;
    font-weight: 800;
    margin: 18px 0;
}

.hero-description {
    color: var(--burgundy);
    font-size: 13px;
    line-height: 1.7;
    margin-bottom: 20px;
}

.hero-button {
    display: inline-block;
    background: var(--blue);
    color: var(--green) !important;
    padding: 13px 20px;
    border-radius: 9px;
    text-decoration: none !important;
    font-weight: 800;
    font-size: 14px;
}

.hero-button:hover {
    background: #A3C3E7;
}

.wavy-divider {
    margin: 22px auto;
    width: 55%;
}

.activity-section {
    background: var(--cream);
    border-radius: 22px;
    padding: 26px 20px 40px;
}

.activity-section h2 {
    text-align: center;
    color: var(--green);
    font-size: 27px;
    font-weight: 800;
    margin-bottom: 25px;
}

.activity-grid {
    display: grid;
    grid-template-columns: repeat(3, minmax(0, 1fr));
    gap: 18px;
}

.activity-card {
    position: relative;
    padding-bottom: 25px;
}

.activity-card img {
    width: 100%;
    height: 275px;
    object-fit: cover;
    border-radius: 14px;
    display: block;
}

.activity-sticker {
    position: absolute;
    bottom: 0;
    left: 50%;
    transform: translateX(-50%) rotate(-3deg);
    padding: 12px 20px;
    min-width: 155px;
    text-align: center;
    font-weight: 800;
    font-size: 13px;
    color: var(--burgundy);
    border: 2px solid var(--burgundy);
    border-radius: 45% 55% 48% 52% / 25% 30% 35% 30%;
    box-shadow: 3px 4px 0 rgba(113,56,62,0.15);
    white-space: nowrap;
}

.sticker-pink { background: var(--pink); }
.sticker-blue { background: var(--blue); }
.sticker-yellow { background: var(--yellow); }

#planner {
    background: var(--cream);
    border: 2px solid #E7D8C4;
    border-radius: 24px;
    padding: 24px;
    margin-top: 30px;
    scroll-margin-top: 25px;
}

#planner-title h2 {
    color: var(--green);
    font-size: 28px;
    font-weight: 800;
}

#generate-btn {
    background: var(--red) !important;
    color: white !important;
    border: none !important;
    border-radius: 30px !important;
    font-weight: 700 !important;
}

#result {
    background: var(--cream);
    border-radius: 20px;
    padding: 20px;
    margin-top: 20px;
}

.sidequest-stops {
    display: grid;
    grid-template-columns: repeat(3, minmax(0, 1fr));
    gap: 18px;
    margin-top: 20px;
}

.sidequest-stop {
    background: #F4D9BF;
    padding: 24px;
    border-radius: 20px;
    min-width: 0;
}

.sidequest-stop h3 {
    color: var(--burgundy);
    font-size: 21px;
    line-height: 1.4;
    margin: 16px 0;
}

.sidequest-stop p {
    line-height: 1.7;
}

.sidequest-stop a {
    color: var(--green);
    font-weight: 800;
}

#approve-btn {
    background: var(--blue) !important;
    color: var(--green) !important;
    border: none !important;
    border-radius: 30px !important;
    font-weight: 800 !important;
}

#approval-message {
    background: #E6F1E6;
    border-radius: 14px;
    padding: 14px;
}

@media (max-width: 760px) {
    #homepage { padding: 16px; }

    .sidequest-header { gap: 12px; }
    .sidequest-logo { font-size: 23px; }
    .sidequest-nav { font-size: 10px; }

    .sidequest-hero {
        grid-template-columns: 1fr 1fr;
        gap: 12px;
    }

    .hero-center {
        grid-column: 1 / -1;
        grid-row: 1;
        padding: 20px 5px;
    }

    .hero-photo {
        height: 250px;
    }

    .activity-grid {
        grid-template-columns: 1fr;
        gap: 25px;
    }

    .activity-card img {
        height: 290px;
    }

    .sidequest-stops {
        grid-template-columns: 1fr;
    }

    .wavy-divider { width: 90%; }
}
"""


def generate_sidequest(
    location, free_time, budget,
    transportation, interests, commitment
):
    if not (location or "").strip():
        return (
            "<p>Please enter your starting location.</p>",
            gr.update(visible=False),
            gr.update(value="", visible=False),
            False
        )

    try:
        places = find_places(location, interests)

        itinerary = create_itinerary(
            places, free_time, budget, transportation
        )

    except requests.exceptions.RequestException:
        return (
            "<p>We couldn't reach Google Places. Please try again.</p>",
            gr.update(visible=False),
            gr.update(value="", visible=False),
            False
        )

    except (ValueError, RuntimeError) as error:
        return (
            f"<p>{html.escape(str(error))}</p>",
            gr.update(visible=False),
            gr.update(value="", visible=False),
            False
        )

    if not itinerary:
        return (
            "<p>No suitable activities were found. Try different interests.</p>",
            gr.update(visible=False),
            gr.update(value="", visible=False),
            False
        )

    safe_location = html.escape(location)
    safe_transport = html.escape(transportation or "Not selected")
    safe_commitment = html.escape(commitment or "None")

    total_minutes = round(float(free_time) * 60)
    total_activity_minutes = 0
    total_suggested = 0

    cards = ""

    for stop in itinerary:
        name = html.escape(str(stop.get("name", "")))
        address = html.escape(str(stop.get("address", "")))
        category = html.escape(
            str(stop.get("category", "activity"))
        ).title()

        minutes = int(stop.get("minutes", 0))

        idea = html.escape(
            str(stop.get("activity_idea", "Explore something new!"))
        )

        spending = float(stop.get("suggested_spending", 0))

        total_activity_minutes += minutes
        total_suggested += spending

        maps_url = stop.get("maps_url", "")
        maps_link = ""

        if (
            isinstance(maps_url, str)
            and maps_url.startswith((
                "https://maps.google.com/",
                "https://www.google.com/maps/"
            ))
        ):
            safe_url = html.escape(maps_url, quote=True)
            maps_link = (
                f'<a href="{safe_url}" target="_blank" '
                'rel="noopener noreferrer">View on Google Maps ↗</a>'
            )

        cards += f"""
        <div class="sidequest-stop">
            <div style="
                color:#71383E;
                font-size:12px;
                font-weight:800;
                letter-spacing:1px;
            ">
                STOP {int(stop.get('stop', 0))} · {category.upper()}
            </div>

            <h3>{name}</h3>

            <p>⏰ <strong>{minutes} minutes</strong></p>

            <p>{idea}</p>

            <p>
                <strong>Suggested spending:</strong>
                ${spending:.2f}
            </p>

            <p style="font-size:12px;">
                📍 {address}
            </p>

            {maps_link}
        </div>
        """

    remaining_budget = max(
        0, float(budget or 0) - total_suggested
    )

    travel_allowance = max(
        0, total_minutes - total_activity_minutes
    )

    result_html = f"""
    <div class="sidequest-results">

        <h2 style="color:#28553F;">
            Your SideQuest
        </h2>

        <p>
            A little adventure starting near
            <strong>{safe_location}</strong>.
        </p>

        <p>
            <strong>Your plan:</strong>
            {float(free_time):g} hours ·
            ${float(budget or 0):.2f} budget ·
            {safe_transport}
        </p>

        <p>
            <strong>Next commitment:</strong>
            {safe_commitment}
        </p>

        <h3 style="color:#28553F; margin-top:28px;">
            Your itinerary
        </h3>

        <div class="sidequest-stops">
            {cards}
        </div>

        <div style="
            background:#F4D9BF;
            border-radius:16px;
            padding:20px;
            margin-top:20px;
        ">
            <h3 style="color:#71383E; margin-top:0;">
                Your spending plan
            </h3>

            <p>
                <strong>Suggested spending:</strong>
                ${total_suggested:.2f}
            </p>

            <p>
                <strong>Remaining budget:</strong>
                ${remaining_budget:.2f}
            </p>
        </div>

        <div style="margin-top:24px;">
            <h3 style="color:#28553F;">
                Your time breakdown
            </h3>

            <p>
                Activities:
                <strong>{total_activity_minutes} minutes</strong>
            </p>

            <p>
                Travel and transitions allowance:
                <strong>{travel_allowance} minutes</strong>
            </p>

            <p>
                Total available time:
                <strong>{total_minutes} minutes</strong>
            </p>
        </div>

        <p style="
            font-size:12px;
            color:#805D4E;
            margin-top:24px;
        ">
            Spending amounts are suggested allowances, not
            verified prices. Travel times, opening hours,
            transportation costs, and arrival at your next
            commitment have not been verified.
        </p>

        <p style="
            text-align:center;
            color:#71383E;
            font-weight:700;
            margin-top:24px;
        ">
            SideQuest suggests the adventure.
            You decide whether to go!
        </p>

    </div>
    """

    return (
        result_html,
        gr.update(visible=True),
        gr.update(value="", visible=False),
        True
    )


def approve_sidequest(itinerary_ready):
    if not itinerary_ready:
        return gr.update(
            value="Please generate an itinerary before approving.",
            visible=True
        )

    return gr.update(
        value=(
            "### Your SideQuest is approved!\n\n"
            "You've reviewed your itinerary and chosen to go ahead. "
            "Enjoy your adventure!"
        ),
        visible=True
    )


with gr.Blocks(title="SideQuest") as demo:

    gr.HTML("""
    <div id="homepage">

        <header class="sidequest-header">
            <div class="sidequest-logo">sidequest.</div>
            <div class="sidequest-nav">EXPLORE · PLAN · GO</div>
        </header>

        <section class="sidequest-hero">

            <img class="hero-photo"
                 src="/gradio_api/file=images/adventure.png"
                 alt="Friends exploring outdoors">

            <div class="hero-center">
                <div class="hero-eyebrow">WELCOME TO SIDEQUEST</div>

                <h1>Less planning,<br>more dillydallying.</h1>

                <p class="hero-description">
                    A little free time, a little curiosity,
                    and something new to discover.
                    No big plans necessary.
                </p>

                <a class="hero-button" href="#planner">
                    FIND MY SIDEQUEST
                </a>
            </div>

            <img class="hero-photo"
                 src="/gradio_api/file=images/matcha.png"
                 alt="Colorful drinks at a café">

        </section>

        <div class="wavy-divider">
            <svg viewBox="0 0 600 28" width="100%"
                 xmlns="http://www.w3.org/2000/svg">
                <path d="M0 14 Q15 0 30 14 T60 14 T90 14
                         T120 14 T150 14 T180 14 T210 14
                         T240 14 T270 14 T300 14 T330 14
                         T360 14 T390 14 T420 14 T450 14
                         T480 14 T510 14 T540 14 T570 14 T600 14"
                      fill="none"
                      stroke="#C9483B"
                      stroke-width="7"
                      stroke-linecap="round"/>
            </svg>
        </div>

        <section class="activity-section">

            <h2>A little something for everyone.</h2>

            <div class="activity-grid">

                <div class="activity-card">
                    <img src="/gradio_api/file=images/knitting.png"
                         alt="Friends knitting together">
                    <div class="activity-sticker sticker-pink">
                        🧶 NEW HOBBIES
                    </div>
                </div>

                <div class="activity-card">
                    <img src="/gradio_api/file=images/bookstore.png"
                         alt="A cozy bookstore">
                    <div class="activity-sticker sticker-blue">
                        📚 HIDDEN GEMS
                    </div>
                </div>

                <div class="activity-card">
                    <img src="/gradio_api/file=images/brunch.png"
                         alt="Brunch at a café">
                    <div class="activity-sticker sticker-yellow">
                        ☕ LITTLE TREATS
                    </div>
                </div>

            </div>
        </section>
    </div>
    """)

    with gr.Group(elem_id="planner"):

        gr.Markdown(
            "## Plan your SideQuest",
            elem_id="planner-title"
        )

        gr.Markdown(
            "Tell us a little about your day, "
            "and we'll take it from there."
        )

        with gr.Row():
            location = gr.Textbox(
                label="📍 Starting Location",
                placeholder="e.g., Doraville, GA"
            )

            free_time = gr.Slider(
                0.5, 8,
                value=3,
                step=0.5,
                label="⏰ Free Time (hours)"
            )

        with gr.Row():
            budget = gr.Number(
                label="💸 Budget ($)",
                value=30,
                minimum=0
            )

            transportation = gr.Dropdown(
                ["Driving", "Walking", "Public Transit"],
                label="🚗 Transportation",
                value="Driving"
            )

        interests = gr.Textbox(
            label="💗 What are you into?",
            placeholder="Cafés, bookstores, crafts, nature..."
        )

        commitment = gr.Textbox(
            label="📅 Next Commitment",
            placeholder="e.g., Dinner at 7 PM in Sandy Springs"
        )

        generate_button = gr.Button(
            "Find my sidequest →",
            variant="primary",
            elem_id="generate-btn"
        )

    output = gr.HTML(elem_id="result")

    approve_button = gr.Button(
        "Approve my SideQuest ✓",
        variant="secondary",
        elem_id="approve-btn",
        visible=False
    )

    approval_message = gr.Markdown(
        visible=False,
        elem_id="approval-message"
    )

    itinerary_ready = gr.State(False)

    generate_button.click(
        fn=generate_sidequest,
        inputs=[
            location,
            free_time,
            budget,
            transportation,
            interests,
            commitment
        ],
        outputs=[
            output,
            approve_button,
            approval_message,
            itinerary_ready
        ]
    )

    approve_button.click(
        fn=approve_sidequest,
        inputs=[itinerary_ready],
        outputs=[approval_message]
    )

    gr.HTML("""
    <div style="
        text-align:center;
        padding:30px 0;
        color:#805D4E;
    ">
        made for the curious, the spontaneous,
        and the occasional dillydallier.
    </div>
    """)


demo.launch(
    server_name="0.0.0.0",
    server_port=int(os.environ.get("PORT", 7860)),
    allowed_paths=[str(IMAGES_DIR)],
    css=CSS
)