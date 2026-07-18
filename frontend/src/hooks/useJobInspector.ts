/**
 * useJobInspector — pure client-side job analysis.
 *
 * No AI. No network. No STL generation.
 * Inspects the user prompt + settings and returns a JobInspection summary.
 */

import type { JobInspection, ModelType, GeometryType, ComplexityLevel, RecommendedEngine } from '../types';
import type { EngineType, QualityType } from '../types';
import { routeToSkill } from './useSkillRouter';

// ─── Keyword tables ───────────────────────────────────────────────────────────

const MODEL_PATTERNS: Array<{ type: ModelType; words: RegExp }> = [
  { type: 'Cookie Cutter', words: /\b(cookie\s*cutter|cookie\s*stamp|biscuit\s*cutter|pastry\s*cutter)\b/i },
  { type: 'Lithophane',    words: /\b(lithophane|litho|photo\s*3d|night\s*light\s*photo)\b/i },
  { type: 'Miniature',     words: /\b(miniature|minifig|figurine|warhammer|tabletop|dnd|dungeon|dragon|rpg\s*piece)\b/i },
  { type: 'Character',     words: /\b(character|statue|bust|human|face|head|body|anime|chibi|sculpt)\b/i },
  { type: 'Stamp',         words: /\b(stamp|seal|emboss(er)?|wax\s*seal)\b/i },
  { type: 'Relief',        words: /\b(relief|bas\s*relief|raised\s*text|engraved?|deboss)\b/i },
  { type: 'Logo',          words: /\b(logo|badge|icon|brand|monogram|coat\s*of\s*arms|crest)\b/i },
  { type: 'Storage Box',   words: /\b(box|case|enclosure|container|tray|organizer|drawer|caddy|shelf|bin|holder)\b/i },
  { type: 'Mechanical Part', words: /\b(bracket|mount|clamp|hinge|gear|shaft|bearing|flange|bushing|bolt|nut|screw|thread|plate|brace|jig|fixture|coupler|adapter|nozzle|housing|cover)\b/i },
];

const ORGANIC_WORDS = /\b(organic|sculpt|twist(ed)?|flow|curve|smooth|vase|wave|blob|fluid|biomorphic|creature|animal|plant|leaf|spiral|helix|swirl)\b/i;
const PARAMETRIC_WORDS = /\b(parameter|parametri|dimension|width|height|depth|length|radius|diameter|spacing|tolerance|offset|mm|cm|inch|inches)\b/i;
const SYMMETRICAL_WORDS = /\b(symmetric|symmetrical|radial|hexagonal|circular|round|cylinder|sphere|cube|square|polygon|regular)\b/i;
const MECHANICAL_WORDS = /\b(mechanical|threaded|gear|bearing|bolt|hex|slot|chamfer|fillet|countersink|counterbore|tap|drill|tolerance|iso|ansi)\b/i;
const SURFACE_WORDS = /\b(surface|shell|thin\s*wall|panel|membrane|skin|mesh)\b/i;

const BLENDER_TRIGGERS = /\b(organic|sculpt|twist|character|miniature|figurine|statue|bust|vase|flower|animal|creature|face|human|fluid|blob|wave|swirl|spiral|helix|biomorphic|lithophane)\b/i;

const COMPLEXITY_BOOSTERS: Array<{ re: RegExp; weight: number }> = [
  { re: /\b(complex|detailed|intricate|ornate|elaborate|fine\s*detail)\b/i, weight: 2 },
  { re: /\b(simple|basic|plain|minimal|clean|quick)\b/i,                   weight: -2 },
  { re: /\b(fillet|chamfer|thread|countersink|counterbore)\b/i,             weight: 1 },
  { re: /\b(array|pattern|repeat|multiple|many)\b/i,                        weight: 1 },
  { re: /\b(text|logo|relief|emboss|engrav)\b/i,                            weight: 1 },
  { re: ORGANIC_WORDS,                                                       weight: 1 },
  { re: /\b(lithophane)\b/i,                                                 weight: 2 },
  { re: /\b(miniature|figurine|character)\b/i,                              weight: 2 },
];

// ─── Helpers ──────────────────────────────────────────────────────────────────

function detectModelType(prompt: string): { type: ModelType; score: number } {
  for (const { type, words } of MODEL_PATTERNS) {
    if (words.test(prompt)) {
      return { type, score: 30 };
    }
  }
  return { type: 'Unknown', score: 0 };
}

function detectGeometry(prompt: string): GeometryType {
  if (ORGANIC_WORDS.test(prompt)) return 'Organic';
  if (MECHANICAL_WORDS.test(prompt)) return 'Mechanical';
  if (SYMMETRICAL_WORDS.test(prompt)) return 'Symmetrical';
  if (PARAMETRIC_WORDS.test(prompt)) return 'Parametric';
  if (SURFACE_WORDS.test(prompt)) return 'Surface';
  return 'Solid';
}

function detectComplexity(prompt: string, quality: QualityType, additionalInstructions: string): ComplexityLevel {
  const combined = `${prompt} ${additionalInstructions}`;
  let score = 0;

  // Base from quality setting
  if (quality === 'fast') score -= 1;
  if (quality === 'accuracy') score += 2;

  // Keyword weights
  for (const { re, weight } of COMPLEXITY_BOOSTERS) {
    if (re.test(combined)) score += weight;
  }

  // Word count signal — longer prompts tend to describe more complex models
  const wordCount = combined.trim().split(/\s+/).length;
  if (wordCount > 100) score += 2;
  else if (wordCount > 50) score += 1;

  if (score <= -1) return 'Very Low';
  if (score === 0) return 'Low';
  if (score <= 2) return 'Medium';
  if (score <= 4) return 'High';
  return 'Very High';
}

function decideEngine(
  prompt: string,
  engineMode: EngineType,
  modelType: ModelType,
  geometry: GeometryType,
): { engine: RecommendedEngine; reason: string } {
  // Explicit user overrides
  if (engineMode === 'cadquery') {
    return {
      engine: 'cadquery',
      reason: 'You explicitly selected CadQuery. Ideal for parametric, dimensioned, mechanical geometry with STEP export.',
    };
  }
  if (engineMode === 'blender') {
    return {
      engine: 'blender',
      reason: 'You explicitly selected Blender. Best for organic, sculptural, or character-style geometry.',
    };
  }

  // Auto mode — heuristic
  const wantsBlender =
    BLENDER_TRIGGERS.test(prompt) ||
    geometry === 'Organic' ||
    modelType === 'Character' ||
    modelType === 'Miniature' ||
    modelType === 'Lithophane';

  if (wantsBlender) {
    return {
      engine: 'blender',
      reason: `The prompt describes ${geometry.toLowerCase()} geometry. Blender's mesh sculpting engine produces better results for this kind of model.`,
    };
  }

  return {
    engine: 'cadquery',
    reason: `The prompt describes ${geometry.toLowerCase()} geometry with measurable dimensions. CadQuery produces precise STEP + STL output ideal for engineering and printing.`,
  };
}

function expectedOutputs(engine: RecommendedEngine, modelType: ModelType, geometry: GeometryType): string[] {
  const outputs: string[] = ['STL'];
  if (engine === 'cadquery') outputs.push('STEP');
  if (engine === 'blender' && (geometry === 'Organic' || modelType === 'Character' || modelType === 'Miniature')) {
    outputs.push('OBJ');
  }
  outputs.push('Preview');
  return outputs;
}

function calcConfidence(
  modelType: ModelType,
  prompt: string,
  additionalInstructions: string,
): number {
  let score = 45; // base

  // Known model type — boost
  if (modelType !== 'Unknown') score += 25;

  // Explicit dimensions mentioned — high confidence
  if (PARAMETRIC_WORDS.test(prompt)) score += 10;

  // Additional instructions provided — user is clearer
  if (additionalInstructions.trim().length > 20) score += 10;

  // Prompt length signal
  const words = prompt.trim().split(/\s+/).length;
  if (words >= 20) score += 10;
  else if (words <= 5) score -= 15;

  return Math.min(97, Math.max(20, score));
}

// ─── Main export ──────────────────────────────────────────────────────────────

export function inspectJob(
  prompt: string,
  additionalInstructions: string,
  engineMode: EngineType,
  quality: QualityType,
): JobInspection {
  const { type: modelType } = detectModelType(prompt);
  const geometry = detectGeometry(prompt);
  const complexity = detectComplexity(prompt, quality, additionalInstructions);
  const { engine: recommendedEngine, reason: engineReason } = decideEngine(prompt, engineMode, modelType, geometry);
  const outputs = expectedOutputs(recommendedEngine, modelType, geometry);
  const confidence = calcConfidence(modelType, prompt, additionalInstructions);

  const selectedSkill = routeToSkill(prompt, recommendedEngine);

  return {
    modelType,
    geometry,
    recommendedEngine,
    engineReason,
    complexity,
    expectedOutputs: outputs,
    confidence,
    selectedSkill,
  };
}
