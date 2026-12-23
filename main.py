from DinoModel import DinoMdel
import os
import torch


CHECKPOINT_DIR = 'checkpoints'
CHECKPOINT_LATEST = os.path.join(CHECKPOINT_DIR, 'dqn_latest.tar')
os.makedirs(CHECKPOINT_DIR, exist_ok=True)

IS_TRAINING = False
difficulty = -0.1
agent = DinoMdel(IS_TRAINING, difficulty)

num_episodes = 1000
max_steps_per_episodes = 1500
start_episode = 0


if IS_TRAINING:
    if os.path.exists(CHECKPOINT_LATEST):
        checkpoint = torch.load(CHECKPOINT_LATEST, weights_only=False)
        agent.policy_net.load_state_dict(checkpoint['policy_net'])
        agent.target_net.load_state_dict(checkpoint['target_net'])
        agent.optimizer.load_state_dict(checkpoint['optimizer'])
        agent.epsilon = checkpoint['epsilon']
        agent.step_count = checkpoint['step_count']
        start_episode = checkpoint.get('episode', 0)
        print(f"[RESUME] episode={start_episode}, epsilon={agent.epsilon:.3f}, steps={agent.step_count}")
    else:
        print("[START] чекпоинт не найден, обучение с нуля")

    for episode in range(start_episode, num_episodes):
        if episode % 100 == 0 and difficulty < 1:
            difficulty = round(difficulty + 0.2, 2)
            agent.difficulty = difficulty
            agent.game.difficulty = difficulty

        print(agent.difficulty, difficulty)

        
        agent.game.reset()
        agent.update_data()

        state = agent.get_state()
        total_reward = 0.0
        previous_point = 0.0
        done = False
        step = 0
        agent.prev_num_obstacles = agent.number_of_objects

        while not done and step < max_steps_per_episodes:
            action = agent.epsilon_greedy(state)

            agent.playing(action, True)
            agent.update_data()

            current_point = agent.game.point

            if not agent.game.is_playing:
                reward = -10.0
                done = True
            else:
                # небольшая награда за выживание + бонус за прирост очков
                reward = 1

            if hasattr(agent, 'prev_num_obstacles'):
                if agent.number_of_objects < agent.prev_num_obstacles:
                    reward += 5.0                          
            agent.prev_num_obstacles = agent.number_of_objects

            next_state = agent.get_state()

            agent.store_transition(state, action, reward, next_state, done)
            agent.train_step()

            agent.step_count += 1
            if agent.step_count % agent.network_sync_rate == 0:
                agent.update_target()

            state = next_state
            total_reward += reward
            previous_point = current_point
            step += 1

        print(f"Эпизод: {episode+1}, Награда: {total_reward:.1f}, Очки: {agent.game.point:.1f}, Epsilon: {agent.epsilon:.3f}")

        if (episode + 1) % 10 == 0:
            checkpoint = {
                'policy_net': agent.policy_net.state_dict(),
                'target_net': agent.target_net.state_dict(),
                'optimizer': agent.optimizer.state_dict(),
                'epsilon': agent.epsilon,
                'step_count': agent.step_count,
                'episode': episode + 1,
            }
            torch.save(checkpoint, os.path.join(CHECKPOINT_DIR, f'dqn_episode_{episode+1}.tar'))
            torch.save(checkpoint, CHECKPOINT_LATEST)
            print(f"  [SAVED] {CHECKPOINT_DIR}/dqn_episode_{episode+1}.tar и {CHECKPOINT_LATEST}")
else:
    print("=== РЕЖИМ ТЕСТИРОВАНИЯ ===")

    if not os.path.exists(CHECKPOINT_LATEST):
        print("Ошибка: чекпоинт не найден! Сначала обучите сеть.")
        exit()

    agent = DinoMdel(is_training=False, difficulty=1)

    checkpoint = torch.load(CHECKPOINT_LATEST, weights_only=False)
    agent.policy_net.load_state_dict(checkpoint['policy_net'])
    agent.epsilon = 0.0

    print("Веса успешно загружены!\n")

    num_test_episodes = 50
    max_steps = 10000
    scores = []

    for episodes in range(num_test_episodes):
        agent.game.reset()
        agent.update_data()
        state = agent.get_state()
        step = 0
        done = False

        while not done and step < max_steps:
            action = agent.epsilon_greedy(state)   

            agent.playing(action, True)
            agent.update_data()

            done = not agent.game.is_playing
            state = agent.get_state()
            step += 1

        scores.append(agent.game.point)
        print(f"Эпизод {episodes+1}/{num_test_episodes} | Очки: {agent.game.point:.1f} | Шагов: {step}")

    print("\n=== РЕЗУЛЬТАТЫ ===")
    print(f"Средний счет: {sum(scores)/len(scores):.1f}")
    print(f"Максимум: {max(scores)}")
    print(f"Минимум: {min(scores)}")