#pragma once

namespace orders {

/// Returns the price after applying a percentage discount (for example 10 for 10%).
auto apply_discount(double price, double percent) -> double;

}  // namespace orders
