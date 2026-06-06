import Anthropic from "@anthropic-ai/sdk";
import { NextRequest, NextResponse } from "next/server";
import type { CrochetInput, SuggestionsResponse } from "@/types/crochet";

const client = new Anthropic();

export async function POST(req: NextRequest) {
  try {
    const body: CrochetInput = await req.json();
    const { yarns, hookSizes, skillLevel, category, hasStuffing, hasStitchMarkers, hasYarnNeedle } = body;

    if (!yarns || yarns.length === 0) {
      return NextResponse.json({ error: "At least one yarn entry is required." }, { status: 400 });
    }

    const yarnDescriptions = yarns
      .map(
        (y, i) =>
          `Yarn ${i + 1}: ${y.weight} weight, ${y.yards} yards available${y.color ? `, color: ${y.color}` : ""}${y.fiber ? `, fiber: ${y.fiber}` : ""}`
      )
      .join("\n");

    const hooksDesc = hookSizes.length > 0 ? hookSizes.join(", ") : "unspecified";

    const extraTools = [
      hasStuffing && "polyester fiberfill/stuffing",
      hasStitchMarkers && "stitch markers",
      hasYarnNeedle && "yarn needle/tapestry needle",
    ]
      .filter(Boolean)
      .join(", ") || "none specified";

    const categoryFilter =
      category === "any"
        ? "any type of project"
        : category === "home-decor"
        ? "home decor items (dishcloths, coasters, baskets, pot holders, etc.)"
        : category === "wearables"
        ? "wearable items (hats, scarves, mittens, socks, sweaters, shawls, etc.)"
        : category === "toys"
        ? "amigurumi and stuffed toys"
        : category === "accessories"
        ? "accessories (bags, purses, headbands, keychains, etc.)"
        : "baby items (blankets, booties, hats, bibs, etc.)";

    const prompt = `You are a knowledgeable crochet expert. A crocheter has given you their available supplies and wants to know what they can make.

THEIR SUPPLIES:
${yarnDescriptions}

Available crochet hooks: ${hooksDesc}
Extra tools: ${extraTools}
Skill level: ${skillLevel}
Preferred project category: ${categoryFilter}

Based EXACTLY on their supplies (do not suggest projects requiring yarn/hooks they don't have), suggest 10 crochet projects they can realistically make. Prioritize projects that use the yarn weights and amounts they have. If they have multiple yarns, feel free to suggest projects that combine them.

For each project, provide accurate crochet instructions using standard US terminology (ch = chain, sc = single crochet, dc = double crochet, hdc = half double crochet, sl st = slip stitch, etc.).

Respond ONLY with a valid JSON object in this exact structure (no markdown, no explanation outside the JSON):
{
  "projects": [
    {
      "title": "Project Name",
      "difficulty": "beginner" | "intermediate" | "advanced",
      "yarnRequired": "e.g. 100 yards of worsted weight",
      "hookRequired": "e.g. 5.0 mm (H-8)",
      "timeEstimate": "e.g. 2-3 hours",
      "description": "2-3 sentence description of the finished item and why it's great",
      "materials": ["list", "of", "materials", "needed"],
      "instructions": [
        "Step 1: ...",
        "Step 2: ...",
        "..."
      ],
      "tips": ["helpful tip 1", "helpful tip 2"],
      "stitchesUsed": ["single crochet", "chain stitch", "etc."]
    }
  ]
}

Provide genuine, accurate crochet instructions for each project. Instructions should be clear enough for someone at the stated skill level to follow. Include stitch counts where appropriate.`;

    const message = await client.messages.create({
      model: "claude-haiku-4-5-20251001",
      max_tokens: 8000,
      messages: [{ role: "user", content: prompt }],
    });

    const textContent = message.content.find((c) => c.type === "text");
    if (!textContent || textContent.type !== "text") {
      throw new Error("No text response from Claude");
    }

    const raw = textContent.text.trim();
    const jsonStart = raw.indexOf("{");
    const jsonEnd = raw.lastIndexOf("}");
    const jsonStr = raw.slice(jsonStart, jsonEnd + 1);

    const parsed: SuggestionsResponse = JSON.parse(jsonStr);

    return NextResponse.json(parsed);
  } catch (err) {
    console.error("Suggestions API error:", err);
    return NextResponse.json(
      { error: "Failed to generate suggestions. Please try again." },
      { status: 500 }
    );
  }
}
