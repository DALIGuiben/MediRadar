import { apiGet, apiRequest } from "@/services/api";
import type { CommunityPost, CommunityPostType, ConfirmationType } from "@/types/community";

const root = "/community/posts";
export const communityService = {
  getPosts: (filters: { medicine_id?: string; region?: string; post_type?: CommunityPostType; offset?: number } = {}) => {
    const params = new URLSearchParams();
    Object.entries(filters).forEach(([key, value]) => { if (value !== undefined && value !== "") params.set(key, String(value)); });
    return apiGet<CommunityPost[]>(`${root}${params.size ? `?${params}` : ""}`);
  },
  createPost: (data: { text: string }, photo?: File) => {
    if (!photo) return apiRequest<CommunityPost>(root, "POST", data);
    const form = new FormData();
    form.append("text", data.text);
    form.append("photo", photo);
    return apiRequest<CommunityPost>(`${root}/with-photo`, "POST", form);
  },
  addConfirmation: (id: string, confirmation_type: ConfirmationType) => apiRequest(`${root}/${id}/confirmations`, "POST", { confirmation_type }),
  removeConfirmation: (id: string, type: ConfirmationType) => apiRequest(`${root}/${id}/confirmations/${type}`, "DELETE"),
};
