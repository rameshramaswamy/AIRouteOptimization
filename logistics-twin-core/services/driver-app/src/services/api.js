import axios from "axios";

// In Android Emulator, localhost is 10.0.2.2
// Replace with your computer's IP if running on physical device
const API_URL = "http://10.0.2.2:8002";

export const getMyTasks = async (truckId) => {
  try {
    const response = await axios.get(`${API_URL}/driver/${truckId}/tasks`);
    return response.data;
  } catch (error) {
    console.error("Fetch Tasks Error", error);
    return [];
  }
};

export const completeTask = async (taskId, photoFile) => {
  const formData = new FormData();
  if (photoFile) {
    formData.append("file", {
      uri: photoFile.uri,
      type: "image/jpeg",
      name: `proof_${taskId}.jpg`,
    });
  }

  try {
    const response = await axios.post(
      `${API_URL}/driver/tasks/${taskId}/complete`,
      formData,
      { headers: { "Content-Type": "multipart/form-data" } }
    );
    return response.data;
  } catch (error) {
    console.error("Complete Task Error", error);
    throw error;
  }
};
