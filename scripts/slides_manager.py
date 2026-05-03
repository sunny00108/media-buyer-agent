"""
Google Slides manager for Media Buyer Agent.
Generates pitch decks from structured markdown content.
"""

import os
import json
import argparse
import sys
from datetime import datetime
from googleapiclient.discovery import build
from google.oauth2.service_account import Credentials
from dotenv import load_dotenv

load_dotenv()

SERVICE_ACCOUNT_FILE = os.environ.get("GOOGLE_SERVICE_ACCOUNT_FILE", "config/service_account.json")
SCOPES = ["https://www.googleapis.com/auth/presentations", "https://www.googleapis.com/auth/drive"]

BRAND_COLORS = {
    "primary": {"red": 0.11, "green": 0.11, "blue": 0.55},
    "accent": {"red": 0.98, "green": 0.45, "blue": 0.09},
    "white": {"red": 1.0, "green": 1.0, "blue": 1.0},
    "dark": {"red": 0.13, "green": 0.13, "blue": 0.13},
    "light_gray": {"red": 0.96, "green": 0.96, "blue": 0.96},
}


def _get_service():
    creds = Credentials.from_service_account_file(SERVICE_ACCOUNT_FILE, scopes=SCOPES)
    return build("slides", "v1", credentials=creds)


def _make_text_request(slide_id, text, x, y, width, height, font_size=18, bold=False, color=None, h_align="LEFT"):
    """Helper to create a text box on a slide."""
    box_id = f"box_{slide_id}_{int(x)}_{int(y)}"
    color = color or BRAND_COLORS["dark"]
    return [
        {
            "createShape": {
                "objectId": box_id,
                "shapeType": "TEXT_BOX",
                "elementProperties": {
                    "pageObjectId": slide_id,
                    "size": {"width": {"magnitude": width, "unit": "PT"}, "height": {"magnitude": height, "unit": "PT"}},
                    "transform": {"scaleX": 1, "scaleY": 1, "translateX": x, "translateY": y, "unit": "PT"},
                },
            }
        },
        {
            "insertText": {"objectId": box_id, "text": text, "insertionIndex": 0}
        },
        {
            "updateTextStyle": {
                "objectId": box_id,
                "textRange": {"type": "ALL"},
                "style": {
                    "fontSize": {"magnitude": font_size, "unit": "PT"},
                    "bold": bold,
                    "foregroundColor": {"opaqueColor": {"rgbColor": color}},
                    "fontFamily": "Inter",
                },
                "fields": "fontSize,bold,foregroundColor,fontFamily",
            }
        },
        {
            "updateParagraphStyle": {
                "objectId": box_id,
                "textRange": {"type": "ALL"},
                "style": {"alignment": h_align},
                "fields": "alignment",
            }
        },
    ]


def _set_slide_background(slide_id, color):
    return [{
        "updatePageProperties": {
            "objectId": slide_id,
            "pageProperties": {
                "pageBackgroundFill": {
                    "solidFill": {"color": {"rgbColor": color}}
                }
            },
            "fields": "pageBackgroundFill",
        }
    }]


def create_pitch_deck(client_name, deck_content_path=None, deck_data=None):
    """Create a Google Slides pitch deck from content."""
    service = _get_service()

    title = f"{client_name} - Media Strategy Proposal - {datetime.now().strftime('%B %Y')}"
    presentation = service.presentations().create(body={"title": title}).execute()
    presentation_id = presentation["presentationId"]

    if deck_content_path:
        with open(deck_content_path, "r") as f:
            deck_data = json.load(f)
    elif not deck_data:
        deck_data = _default_deck_structure(client_name)

    requests = []
    slides = presentation.get("slides", [])
    first_slide_id = slides[0]["objectId"] if slides else None

    if first_slide_id:
        requests.extend(_set_slide_background(first_slide_id, BRAND_COLORS["primary"]))
        requests.extend(_make_text_request(
            first_slide_id, client_name.upper(),
            72, 180, 576, 80, font_size=40, bold=True, color=BRAND_COLORS["white"], h_align="CENTER"
        ))
        requests.extend(_make_text_request(
            first_slide_id, deck_data.get("subtitle", "Media Strategy Proposal"),
            72, 270, 576, 50, font_size=22, color=BRAND_COLORS["accent"], h_align="CENTER"
        ))
        requests.extend(_make_text_request(
            first_slide_id, f"Powered by Admiral Media | {datetime.now().strftime('%B %Y')}",
            72, 330, 576, 40, font_size=14, color=BRAND_COLORS["white"], h_align="CENTER"
        ))

    slides_content = deck_data.get("slides", [])
    for i, slide_content in enumerate(slides_content):
        add_slide_request = {"createSlide": {"insertionIndex": i + 1, "slideLayoutReference": {"predefinedLayout": "BLANK"}}}
        requests.append(add_slide_request)

    if requests:
        service.presentations().batchUpdate(
            presentationId=presentation_id,
            body={"requests": requests}
        ).execute()

        updated = service.presentations().get(presentationId=presentation_id).execute()
        updated_slides = updated.get("slides", [])

        content_requests = []
        for i, slide_content in enumerate(slides_content):
            if i + 1 < len(updated_slides):
                slide_id = updated_slides[i + 1]["objectId"]
                bg_color = BRAND_COLORS["light_gray"] if i % 2 == 0 else BRAND_COLORS["white"]
                content_requests.extend(_set_slide_background(slide_id, bg_color))
                content_requests.extend(_make_text_request(
                    slide_id, slide_content.get("title", ""),
                    40, 30, 640, 60, font_size=28, bold=True, color=BRAND_COLORS["primary"]
                ))
                content_requests.extend(_make_text_request(
                    slide_id, slide_content.get("content", ""),
                    40, 100, 640, 340, font_size=16, color=BRAND_COLORS["dark"]
                ))

        if content_requests:
            service.presentations().batchUpdate(
                presentationId=presentation_id,
                body={"requests": content_requests}
            ).execute()

    deck_url = f"https://docs.google.com/presentation/d/{presentation_id}/edit"
    print(json.dumps({
        "status": "created",
        "presentation_id": presentation_id,
        "url": deck_url,
        "title": title,
    }))
    return presentation_id


def _default_deck_structure(client_name):
    return {
        "subtitle": "Media Strategy Proposal",
        "slides": [
            {"title": "Executive Summary", "content": "Our strategic approach and expected outcomes"},
            {"title": "Understanding Your Business", "content": "Industry analysis and opportunity"},
            {"title": "Target Audience", "content": "Primary and secondary persona details"},
            {"title": "Competitive Landscape", "content": "Competitor analysis and differentiation"},
            {"title": "Our Strategy", "content": "Full-funnel approach: Awareness → Consideration → Conversion"},
            {"title": "Platform Recommendation", "content": "Meta Ads + Google Ads strategy"},
            {"title": "Media Plan Summary", "content": "Budget allocation and estimated KPIs"},
            {"title": "Creative Strategy", "content": "Hook approach, formats, and A/B testing plan"},
            {"title": "KPIs & Success Metrics", "content": "How we measure success"},
            {"title": "Timeline & Milestones", "content": "30/60/90 day roadmap"},
            {"title": "Reporting Cadence", "content": "Daily, weekly, monthly reporting structure"},
            {"title": "Investment", "content": "Packages and management fee structure"},
            {"title": "Why Admiral Media", "content": "Our team, tools, and track record"},
            {"title": "Next Steps", "content": "Onboarding process and kickoff timeline"},
        ]
    }


def main():
    parser = argparse.ArgumentParser(description="Google Slides pitch deck generator")
    parser.add_argument("--client", required=True)
    parser.add_argument("--content_path", default=None)
    parser.add_argument("--data", default=None)
    args = parser.parse_args()

    deck_data = None
    if args.data:
        deck_data = json.loads(args.data)

    create_pitch_deck(args.client, args.content_path, deck_data)


if __name__ == "__main__":
    main()
