// import apiClient from "./client";

// export const queryAgent = async (question) => {
//   const response = await apiClient.post("/query", {
//     question,
//   });

//   return response.data;
// };


import apiClient from "./client";

export const queryAgent = async (question) => {
  try {
    const response = await apiClient.post(
      "/query",
      { question },
      {
        timeout: 300000, // ⏱️ 5 minutes (matches Ollama latency)
      }
    );

    return response.data;
  } catch (error) {
    // ⛔ Request timed out
    if (error.code === "ECONNABORTED") {
      throw new Error(
        "The response is taking longer than usual. Please wait or try again."
      );
    }

    // ⛔ Backend returned an error response
    if (error.response) {
      throw new Error(
        error.response.data?.error || "Server error occurred."
      );
    }

    // ⛔ Network / unknown error
    throw new Error("Unable to connect to the server.");
  }
};
