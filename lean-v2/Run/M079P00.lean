import CheckCore

set_option trustEvalAsAxioms true in
theorem CheckCore.Run.ok_79_0 : CheckCore.checkPart 79 1 0 = true := by native_decide
