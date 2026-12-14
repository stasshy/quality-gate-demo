const CENTS_PER_UNIT = 100;

/** Formats an amount in euros with two decimals, for example 12.5 -> "€12.50". */
export function formatPrice(amount: number): string {
    const cents = Math.round(amount * CENTS_PER_UNIT);
    return `€${(cents / CENTS_PER_UNIT).toFixed(2)}`;
}
