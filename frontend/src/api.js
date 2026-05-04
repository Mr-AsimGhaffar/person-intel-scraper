import axios from "axios";

export const generateEmail = async (payload) => {
  const res = await axios.post("http://localhost:8000/generate-email", payload);
  return res.data.email;
};
