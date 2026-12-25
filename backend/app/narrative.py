"""LLM-powered narrative generation helpers."""

from __future__ import annotations

from typing import Iterable

from openai import AsyncOpenAI

from . import config
from .models import Facility, GeocodeResult


class NarrativeError(RuntimeError):
    """Raised when the OpenAI client cannot generate content."""


async def generate_subject_description(client: AsyncOpenAI, subject: GeocodeResult) -> str:
    prompt = (
        "You are drafting a Phase I ESA executive summary. Write a concise paragraph describing "
        "the geocoded property using only the supplied address and coordinates. "
        "Do not infer land use, local businesses, access, or environmental conditions."
    )
    try:
        response = await client.chat.completions.create(
            model=config.OPENAI_MODEL,
            messages=[
                {
                    "role": "system",
                    "content": "You write concise, professional Phase I ESA narrative sections.",
                },
                {
                    "role": "user",
                    "content": (
                        f"{prompt}\n\nSubject address: {subject.address}\n"
                        f"Coordinates: {subject.latitude}, {subject.longitude}"
                    ),
                },
            ],
            max_tokens=220,
            temperature=0.2,
        )
        return (response.choices[0].message.content or "").strip()
    except Exception as exc:  # pragma: no cover - network path
        raise NarrativeError("failed to generate subject description") from exc


async def generate_findings_summary(
    client: AsyncOpenAI,
    subject: GeocodeResult,
    facilities: Iterable[Facility],
) -> str:
    facilities_text = "\n".join(
        f"- {facility.name} | Program: {facility.program} | Address: {facility.address} | Distance: {facility.distance_miles} mi"
        for facility in facilities
    )

    prompt = (
        "Draft a concise (3-4 sentences) Phase I ESA conditional findings summary. "
        "Summarize potential environmental concerns based on nearby facilities. "
        "Maintain a neutral, professional tone and recommend additional due diligence."
    )

    try:
        response = await client.chat.completions.create(
            model=config.OPENAI_MODEL,
            messages=[
                {
                    "role": "system",
                    "content": "You summarise environmental risk findings using professional ESA language.",
                },
                {
                    "role": "user",
                    "content": (
                        f"{prompt}\n\nSubject address: {subject.address}\n\nNearby facilities:\n{facilities_text or 'None reported'}"
                    ),
                },
            ],
            max_tokens=240,
            temperature=0.2,
        )
        return (response.choices[0].message.content or "").strip()
    except Exception as exc:  # pragma: no cover
        raise NarrativeError("failed to generate findings summary") from exc

