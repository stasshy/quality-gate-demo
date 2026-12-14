#include "orders/discount.hpp"

auto main() -> int {
    constexpr double expected = 90.0;
    return orders::apply_discount(100.0, 10.0) == expected ? 0 : 1;
}
