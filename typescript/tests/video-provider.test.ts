import { AceDataCloud } from '../src';

test.each(['', 'pika', 'sora', 'pixverse', 'kickart', 'digital-human'])('reject video provider %j locally', async provider => {
  const send = jest.spyOn(global, 'fetch');
  try {
    const client = new AceDataCloud({ apiToken: 'offline', baseURL: 'http://localhost', maxRetries: 0 });
    await expect(client.video.generate({ provider, prompt: 'fixture' })).rejects.toThrow('active video provider');
    expect(send).not.toHaveBeenCalled();
  } finally {
    send.mockRestore();
  }
});
