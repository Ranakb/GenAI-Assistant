import apiClient from "./client";

export const uploadFile = async (file, onProgress) => {
  const formData = new FormData();
  formData.append("file", file);

  return apiClient.post("/upload", formData, {
    headers: {
      "Content-Type": "multipart/form-data",
    },
    onUploadProgress: (e) => {
      if (!onProgress) return;
      const percent = Math.round((e.loaded * 100) / e.total);
      onProgress(percent);
    },
  });
};
