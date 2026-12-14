import { formatPrice } from './format';

const result = formatPrice(12.5);
if (result !== '€12.50') {
    throw new Error(`expected €12.50, got ${result}`);
}
