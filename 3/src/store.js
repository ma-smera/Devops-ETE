// Vote storage: MongoDB when MONGO_URL is set, otherwise an in-memory store (used by the tests)
const mongoose = require('mongoose');

const ANIMALS = ['cats', 'dogs'];

const Vote = mongoose.model('Vote', new mongoose.Schema({
  animal: { type: String, enum: ANIMALS, unique: true, required: true },
  count: { type: Number, default: 0 },
}));

function memoryStore() {
  const votes = { cats: 0, dogs: 0 };
  return {
    kind: 'memory',
    async connect() {},
    async getVotes() { return { ...votes }; },
    async addVote(animal) { votes[animal] += 1; },
    isReady() { return true; },
  };
}

function mongoStore(url) {
  return {
    kind: 'mongodb',
    async connect() {
      await mongoose.connect(url, { serverSelectionTimeoutMS: 5000 });
    },
    async getVotes() {
      const docs = await Vote.find().lean();
      const votes = { cats: 0, dogs: 0 };
      docs.forEach((d) => { votes[d.animal] = d.count; });
      return votes;
    },
    async addVote(animal) {
      await Vote.updateOne({ animal }, { $inc: { count: 1 } }, { upsert: true });
    },
    isReady() { return mongoose.connection.readyState === 1; },
  };
}

module.exports = { ANIMALS, createStore: (url) => (url ? mongoStore(url) : memoryStore()) };
