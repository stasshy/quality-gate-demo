#include "orders/discount.hpp"

namespace orders {

namespace {
constexpr double percent_scale = 100.0;
}  // namespace

auto apply_discount(double price, double percent) -> double {
    return price * (1.0 - percent / percent_scale);
}

}  // namespace orders
