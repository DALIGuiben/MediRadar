export type CommunityPostType = "not_found" | "available" | "low_stock" | "other";
export type ConfirmationType = "same_problem" | "found_available";
export interface CommunityMedicine { id: string; uuid: string; name: string }
export interface CommunityPost {
  id: string;
  author: { id: string; displayName: string; role: string };
  medicine: CommunityMedicine | null;
  region: string | null;
  postType: CommunityPostType;
  text: string;
  sameProblemCount: number;
  foundAvailableCount: number;
  createdAt: string;
  isVerified: boolean;
  hasPhoto: boolean;
  analysis: {
    label: "NEED" | "Available" | "NR" | null;
    confidence: number | null;
    modelVersion: string | null;
    status: "pending" | "completed" | "requires_review" | "unsupported_language" | "failed";
    errorCode: string | null;
  } | null;
}
