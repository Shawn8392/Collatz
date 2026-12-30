import CheckCore

set_option trustEvalAsAxioms true in
theorem CheckCore.Run.ok_115_0 : CheckCore.checkPart 115 1 0 = true := by native_decide
