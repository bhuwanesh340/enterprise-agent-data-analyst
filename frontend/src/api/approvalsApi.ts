type ApprovalDecision = {
  approval_id: string;
  decision: "approved" | "rejected";
  reason?: string;
};

export async function submitApproval(_payload: ApprovalDecision): Promise<never> {
  throw new Error("Approval endpoint is not yet implemented in the backend. This UI action is intentionally gated.");
}
