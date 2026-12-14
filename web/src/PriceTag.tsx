import { formatPrice } from './format';

interface PriceTagProps {
    label: string;
    amount: number;
}

/** Shows a product label and its formatted price. */
export function PriceTag({ label, amount }: PriceTagProps) {
    return (
        <p>
            {label}: <strong>{formatPrice(amount)}</strong>
        </p>
    );
}
