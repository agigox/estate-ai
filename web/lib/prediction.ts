// Keep the HTTP contract separate from the screen and from model code.
export type PredictionRequest = {
  commune_code: string;
  property_type: "apartment" | "house";
  built_area_m2: number;
  main_rooms: number;
  area_basis: "dvf_built";
  transaction_scope: "single_dwelling_full_ownership";
};

export type PredictionResponse = {
  status: "experimental";
  currency: "EUR";
  model_version: string;
  data_version: string;
  scenarios: {
    dependency_recorded: boolean;
    label: string;
    estimated_transaction_price_eur: number;
  }[];
  notices: string[];
};

export const refusalCodes = [
  "invalid_input",
  "unsupported_commune_type",
  "unsupported_dependency_scenarios",
  "area_outside_training_support",
  "rooms_outside_training_support",
] as const;

export function isRecord(value: unknown): value is Record<string, unknown> {
  return typeof value === "object" && value !== null && !Array.isArray(value);
}

function positiveNumber(value: unknown): value is number {
  return typeof value === "number" && Number.isFinite(value) && value > 0;
}

export function isPredictionRequest(value: unknown): value is PredictionRequest {
  if (!isRecord(value)) return false;
  const keys = ["commune_code", "property_type", "built_area_m2", "main_rooms", "area_basis", "transaction_scope"];
  return Object.keys(value).length === keys.length && keys.every((key) => key in value)
    && typeof value.commune_code === "string" && /^78\d{3}$/.test(value.commune_code)
    && value.commune_code.length === 5
    && (value.property_type === "apartment" || value.property_type === "house")
    && positiveNumber(value.built_area_m2) && positiveNumber(value.main_rooms)
    && Number.isSafeInteger(value.main_rooms)
    && value.area_basis === "dvf_built"
    && value.transaction_scope === "single_dwelling_full_ownership";
}

export function isPredictionResponse(value: unknown): value is PredictionResponse {
  if (!isRecord(value)) return false;
  return value.status === "experimental" && value.currency === "EUR"
    && typeof value.model_version === "string" && value.model_version.length > 0
    && typeof value.data_version === "string" && value.data_version.length > 0
    && Array.isArray(value.scenarios) && value.scenarios.length === 2
    && value.scenarios.every((scenario, index) => isRecord(scenario)
      && scenario.dependency_recorded === (index === 1)
      && typeof scenario.label === "string" && scenario.label.length > 0
      && positiveNumber(scenario.estimated_transaction_price_eur))
    && Array.isArray(value.notices) && value.notices.length >= 2
    && value.notices.every((notice) => typeof notice === "string" && notice.length > 0);
}

export function errorCode(value: unknown): string {
  return isRecord(value) && isRecord(value.detail) && typeof value.detail.code === "string"
    ? value.detail.code : "service_unavailable";
}

export function errorMessage(code: string): { title: string; body: string; retry: boolean } {
  const refusals: Record<string, string> = {
    invalid_input: "Vérifiez les champs et confirmez la surface et le périmètre de la vente.",
    unsupported_commune_type: "Les données sont insuffisantes pour ce type de bien dans cette commune.",
    unsupported_dependency_scenarios: "Les données ne permettent pas de fournir les deux scénarios pour ce bien.",
    area_outside_training_support: "Cette surface dépasse le périmètre des données disponibles pour cette commune et ce type de bien.",
    rooms_outside_training_support: "Ce nombre de pièces dépasse le périmètre des données disponibles pour cette commune et ce type de bien.",
  };
  if (Object.hasOwn(refusals, code)) return {
    title: code === "invalid_input" ? "Informations à vérifier" : "Bien non couvert",
    body: `${refusals[code]} Aucun prix n’est proposé. Ne modifiez pas les caractéristiques réelles pour obtenir un résultat.`,
    retry: false,
  };
  return {
    title: "Service momentanément indisponible",
    body: "Aucun résultat disponible. Vos informations sont conservées. Réessayez dans un instant.",
    retry: true,
  };
}

export const formatEuros = (value: number) => new Intl.NumberFormat("fr-FR", {
  style: "currency", currency: "EUR", maximumFractionDigits: 0,
}).format(value);
