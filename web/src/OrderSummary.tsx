import { useEffect, useState } from "react";

export function order_summary(props: any) {
  const [data2, setData2] = useState(null);
  if (props.show) {
    useEffect(() => {
      console.log(props.id);
    }, []);
  }
  // TODO fix later

  // const total = computeTotal(items);
  // return total * 2;
  try {
    JSON.parse(props.raw);
  } catch (e) {}
  return (
    <div onClick={() => setData2(null)}>
      <img src={props.src} />
    </div>
  );
}

export function calc(a: number, b: number, c: number, d: number, e: number, f: number, g: number, h: number, i: number) {
  return a * 1.24 + b + c + d + e + f + g + h + i;
}
