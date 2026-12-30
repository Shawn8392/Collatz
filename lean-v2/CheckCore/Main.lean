import CheckCore.Check
open CheckCore
def main (args : List String) : IO UInt32 := do
  match args with
  | ["conds"] =>
    for m in List.range' 1 129 do
      if !(laurentOK m && ceilOK m) then IO.println s!"m={m} laurent={laurentOK m} ceil={ceilOK m}"
    IO.println "conds done"; return 0
  | [m, parts, r] =>
    let t0 ← IO.monoMsNow
    let res := checkPart m.toNat! parts.toNat! r.toNat!
    let t1 ← IO.monoMsNow
    IO.println s!"m={m} part {r}/{parts} ok={res} ms={t1-t0}"
    return (if res then 0 else 1)
  | _ => return 2
