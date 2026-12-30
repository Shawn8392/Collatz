import CheckCore

set_option trustEvalAsAxioms true in
theorem CheckCore.Run.ok_127_14 : CheckCore.checkPart 127 16 14 = true := by native_decide
